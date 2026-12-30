"""Dört evre için ayrı TCG pencereleri. Geçici derleme dışında kaynak değişmez."""
import argparse
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D.parent/'aygit238'))
import olc
from olc import tek

TABAN = '3bddef794b6e4d27e3c872a3386ba4d0e548f52b'
GECIS = 'ayrac238(); ayrac238();'


def kur(w, eski):
    olc.suruculer(w, False)
    if eski:
        for alan in ('nvme', 'ahci', 'usb', 'fs'):
            for p in Path('drivers', alan).glob('*.kem'):
                (w/p).write_bytes(subprocess.check_output(['git', 'show', f'{TABAN}:{p}']))


def program(ad):
    s = tek(olc.kaynak(ad), '[4096,65536,1048576]', '[4096]')
    if ad == 'virtio':
        # Geçici birimde mevcut tek satırlık saat okuyucusunu ayraç olarak
        # ayır. Olağan vade okumaları hâlâ aynı saati doğrudan okur.
        s = tek(s, 'işlev ayrac238() { bm_tsc_oku(); }', '')
        s = tek(s, 'işlev dma_sayac() -> tam64 { ver bm_tsc_oku(); }',
                'işlev ayrac238() -> tam64 { ver bm_tsc_oku(); }')
        # Ölçüm ayraçları yalnız okuma ve yazmada çalışır, FLUSH dışarıda.
        s = tek(s, 'vblk_gonder(base);', 'vblk_gonder(base,tip);')
        s = tek(s, 'vblk_gonder(base: tam64)', 'vblk_gonder(base: tam64,tip: tam32)')
        for satir in ('vblk_y16(av + 4 + slot,', 'değişken bas: tam64=dma_sayac();\n    iken vblk_o16(usaddr)',
                      'vblk_dsb();\n    eğer vblk_o8(vblk_dma + DO_STATUS)'):
            s = tek(s, satir, 'eğer tip!=4 { '+GECIS+' }\n    '+satir)
        return s.replace('dma_sayac()', 'bm_tsc_oku()')
    zil, son = {'nvme': ('adim==24', 'adim==31'), 'ahci': ('adim==39', 'adim==44'),
                'usb': ('t==4', 't==7')}[ad]
    s = tek(s, 'yaz: tam64; bekle:', 'yaz: tam64; izle: mantıksal; bekle:')
    s = tek(s, 'oku:0,yaz:0,', 'oku:0,yaz:0,izle:yanlış,')
    s = tek(s, 'ayrac238();\n    eğer yaz', 'say.izle=doğru; ayrac238();\n    eğer yaz')
    # USB'de CBW ve veri evrelerinden sonra sıradaki TD hazırlığı başlar.
    if ad == 'usb':
        s = tek(s, 'değişken r: GcIstek=usb_depo_adim', '''
        eğer say.izle ve ((s.t==7 ve (s.evre==1 veya (s.evre==2 ve s.is==11))) veya
                          (s.t==8 ve s.evre==2)) { '''+GECIS+''' }
        değişken r: GcIstek=usb_depo_adim''')
    return tek(s, '        y=bm_yurut(bar,r);', f'''
        eğer say.izle ve (s.{zil} veya s.{son}) {{ {GECIS} }}
        y=bm_yurut(bar,r);
        eğer say.izle ve s.{zil} {{ {GECIS} }}''')


def olcum(ad, tekrar=1, eski=False):
    adet = 24 if ad == 'usb' else 8
    ilk, son = olc.imajlar()
    bek = bytearray(ilk)
    bas = 1048576+4096
    bek[bas:bas+4096] = son[bas:bas+4096]
    with TemporaryDirectory(dir='build', prefix='evre247-') as td:
        w = Path(td)
        tablo, aralik = olc.derle(w, ad, eski, program(ad), kur)
        olc.sayac(w, tablo, aralik)
        for _ in range(tekrar):
            olc.sifirla(w, tablo, adet)
            b = olc.calistir(w, olc.komut(w, ad)+['-kernel', w/'k.elf'], ilk,
                             ('VIRTIO OK' if ad == 'virtio' else 'BM_'+ad.upper()+' OK').encode())
            assert (w/'disk.img').read_bytes() == bek, ('imaj', ad)
            io = re.findall(rb'SAY238\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)', b)
            assert len(io) == 2, b
            pencere = olc.oku_sayac(w, tablo, adet)
            for i, say in enumerate(io):
                xs = pencere[i*adet//2:(i+1)*adet//2]
                assert all(x.get('ayrac238') == 5 for x in xs), xs
                evre = [sum(sum(x.values()) for x in xs[j::4]) for j in range(4)]
                oku, yaz, tur, us = map(int, say)
                if ad == 'virtio':
                    tur, kalan = divmod(xs[2].get('dma_soluklan', 0), 2)
                    assert not kalan
                yield (ad, 'OY'[i], *evre, sum(evre), oku, yaz, tur, us)


# Yükle değişen beklemeyi ayrı tut. Tavanların altında bir miktar
# derleyici payı var, tek parçalık ek kopya bu paya sığmıyor.
TAVAN = {('nvme', 'O'): 7500, ('ahci', 'O'): 8400, ('usb', 'O'): 11000,
         ('usb', 'Y'): 10300}


def denetle(r, eski=False):
    ad, yon, hazir, zil, bekle, bitir, toplam, oku, yaz, tur, us = r
    assert min(hazir, zil, bekle, bitir) > 0 and toplam == sum(r[2:6]), ('evre', r)
    if not eski and (ad, yon) in TAVAN:
        assert toplam-bekle <= TAVAN[ad, yon], ('sabit', r)
    assert yaz == dict(nvme=2, ahci=2, usb=6, virtio=1)[ad], ('zil', r)
    assert (8*tur <= us <= 1000*tur if ad != 'virtio' else us == 0), ('süre', r)
    assert (oku >= 1 if ad in ('ahci', 'nvme') else oku == 0), ('yazmaç', r)


def calistir(adlar, tekrar=1, eski=False):
    print('aygıt\työn\thazırlık\tzil\tbekleme\ttamamlama\tham\toku\tyaz\ttur\tus')
    for ad in adlar:
        for r in olcum(ad, tekrar, eski):
            denetle(r, eski)
            print(*r, sep='\t', flush=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('ad', nargs='*')
    p.add_argument('-n', type=int, default=1)
    p.add_argument('--taban', action='store_true')
    a = p.parse_args()
    calistir(a.ad or olc.AYGIT, a.n, a.taban)
