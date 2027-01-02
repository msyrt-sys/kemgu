"""H6. Yalıtılmış x86 PXE konuğu ve seri konsol."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic
import os
import shutil

# CI koşucusunda QEMU/OVMF (ve PIL) yok: içe aktarmalardan ÖNCE bildirerek atla (dalga75.py ile aynı kural).
if __name__ == '__main__' and not (shutil.which('qemu-system-x86_64') and Path('/usr/share/OVMF/OVMF_CODE_4M.fd').exists()):
    print('ATLANDI (QEMU veya OVMF yok): dalga76')
    raise SystemExit(0)

from dalga73_pxe import derle, pxe, uret
from masa_soket import oturum
from masa_gecis import gecis
from masa_olay import kayit
from masa_tur import Usb, tur
from masa_dayanim import dongu, durgun, Bellek, olc as bellek_olc, simgeler
from surec_kahin import fiziksel_cerceve_haritasi
from masa_temel import duvar_ornekleri
import omur86
from masa_oturum import gunluk, oturum_olc
import masaustu_denetle
from unittest.mock import patch
from masa_ozet import ozetler
from gorunum139 import pencere
from masa_piksel import karsilastir, model
from PIL import Image
from ovmf_gop_kipi import gop_kipi
from ramdisk import TEL, oku, paket as ram_paketi
from dalga12_imaj import gpt, DATA, ESP
from surec_elf import derle as elf


DAYANIM = ('kisa', 'uzun')


def boyut(d):
    # Python: len(paket) - (64 bayt başlık + 64 bayt imza).
    uygulama = (d/'rd/KEMGU/MASAUSTU.ELF').stat().st_size
    paket = (d/'KEMGU.RD').stat().st_size
    assert 0 < uygulama < paket-128 <= TEL, (uygulama, paket)
    return uygulama, paket


def hazirla(w, c):
    w.mkdir(parents=True)
    with ThreadPoolExecutor(2) as havuz:
        cekirdek = havuz.submit(derle, w, c)
        kaynak = Path('test/kullanici/masaustu.kem')
        if os.environ.get('H6_KARE') == '1':
            from dalga43_profil import olcum_kaynagi
            kaynak = olcum_kaynagi(kaynak, w)
        elf('build/'+c, kaynak, w/'masa.elf')
        cekirdek.result()
    (w/'test.key').write_bytes(os.urandom(32))
    # Aynı çekirdek ve yayımlayıcı için tek EFI üret. Her deneye ayrı
    # imzalanmış RAM diski ve ayrı OVMF değişken deposu ver.
    bos = w/'bos-rd'
    bos.mkdir()
    uret(w/'k.elf', w, w/'test.key', 3, '10.0.2.2', c, ramdisk=bos)


def paketle(w, c, kip):
    d = w/kip
    k = d/'rd/KEMGU'
    k.mkdir(parents=True)
    (k/'ILK.TXT').write_bytes(b'ok')
    if kip not in ('bos', 'degisti'):
        (k/'MASAUSTU.ELF').write_bytes((w/'masa.elf').read_bytes())
    if kip == 'temel':
        omur86.hazirla(k, c)
        (k/'RESIM.PNG').write_bytes(duvar_ornekleri()[0][1])
    if kip == 'degisti':
        # Kabuk tek işlemde uzun FAT zincirini silemez. Küçük, geçerli bir
        # ELF ile imzalı dosyanın sonradan yer değiştirmesini ölç.
        elf('build/'+c, Path('test/kullanici/merhaba.kem'), k/'MASAUSTU.ELF')
    if kip in ('oto', 'imza', 'kucuk', 'orta', *DAYANIM):
        (k/'MASA.CFG').write_bytes(b'ac\n')
    for ad in ('KEMGU.EFI', 'KEMGU.KGU'):
        (d/ad).write_bytes((w/ad).read_bytes())
    (d/'KEMGU.RD').write_bytes(ram_paketi(k.parent, w/'test.key', 3))
    if kip != 'bos':
        print(c, kip, 'ELF ve KEMRAM1', *boyut(d), flush=True)
    return d


def ekran(q, d, gen, yuk):
    yol = d/'ekran.ppm'
    q.call('screendump', {'filename': str(yol)})
    with Image.open(yol) as resim:
        assert resim.size == (gen, yuk), resim.size
        return resim.tobytes()


def cerceveler(m):
    m.q.call('stop')
    try:
        return fiziksel_cerceve_haritasi(m.oku, m.sayi('uefi_surec_ayirici'))
    finally:
        m.q.call('cont')


def olc(w, c, kip):
    d = paketle(w, c, kip)
    cmd = pxe(d, d)+['-no-reboot']
    if kip == 'dolu' or kip in DAYANIM:
        cmd[cmd.index('-netdev')+1] += ',hostfwd=tcp:127.0.0.1:0-:9001'
    if kip in ('imza', 'oto', 'temel'):
        # Takılı FAT bölümlerinde de aynı ELF var. Yalnız imzalı RAM geçerli.
        (d/'veri.fat').write_bytes(oku(d/'rd'))
        gpt(d/'nvme.img', [(d/'veri.fat', 0, DATA)])
        cmd += ['-drive', f'if=none,file={d}/nvme.img,format=raw,id=n',
                '-device', 'nvme,drive=n,serial=K76']
    if kip == 'oto':
        cmd += ['-device', 'usb-kbd,bus=x.0', '-device', 'usb-mouse,bus=x.0']
    if kip == 'imza':
        gpt(d/'usb.img', [(d/'veri.fat', 0, ESP)])
        cmd += ['-drive', f'if=none,file={d}/usb.img,format=raw,id=u',
                '-device', 'usb-storage,bus=x.0,drive=u,bootindex=2']
        rd = d/'KEMGU.RD'
        veri = bytearray(rd.read_bytes())
        veri[64] ^= 1
        rd.write_bytes(veri)
    cmd[cmd.index('-vga')+1] = 'std'
    gen, yuk = {'kucuk': (640, 480), 'orta': (800, 600)}.get(kip, (1024, 768))
    gop_kipi(d/'vars.fd', (gen, yuk))
    with oturum(d, cmd, kip == 'dolu') as (q, s):
        t = monotonic()
        q.call('cont')
        v = s.bekle(sure=150)
        assert v.count(b'KEMGU EFI GIRIS') == 1 and b'KEMGU EFI AG IMZA OK' in v
        if kip == 'imza':
            assert b'RAMDISK RED imza' in v and b'DISK usb0' in v and b'DISK nvme0' in v
            assert b'imzali masaustu yok' in s.komut('masaustu ac')
            assert b'\ntamam\n' in s.komut('echo tamam')
            return
        assert b'RAMDISK ag 67108864 imzali' in v
        print(c, kip, 'kabuk saniye', round(monotonic()-t, 2), flush=True)
        assert f'GOP {gen} {yuk} {gen*4} 1'.encode() in v, v[-300:]
        if kip not in ('oto', 'kucuk', 'orta', *DAYANIM):
            liste = s.komut('ls /mnt/agram/KEMGU')
            assert (b'\nMASAUSTU.ELF\n' in liste) == (kip != 'bos'), liste[-160:]
            if kip == 'bos':
                assert b'imzali masaustu yok' in s.komut('masaustu ac')
                return
            assert b'MASAUSTU ATLANDI otomatik acilis kapali' in liste, liste[:120]
            if kip == 'degisti':
                for komut in ('sil /mnt/agram/KEMGU/MASAUSTU.ELF', 'yaz /mnt/agram/KEMGU/MASAUSTU.ELF deneme'):
                    sonuc = s.komut(komut)
                    assert b'HATA' not in sonuc, sonuc[-150:]
                assert b'\ndeneme\n' in s.komut('cat /mnt/agram/KEMGU/MASAUSTU.ELF')
                assert b'masaustu degisti' in s.komut('masaustu ac')
                return
            if kip == 'temel':
                for komut in ('kopyala /mnt/agram/KEMGU/RESIM.PNG /ram/resim.png', 'cd /ram'):
                    assert b'HATA' not in s.komut(komut)
                assert b'\nresim.png\n' in s.komut('ls')
                bellek = Bellek(w, q)
                taban = bellek_olc(bellek)
                ilk_harita, bos = cerceveler(bellek)
            ac = s.komut('masaustu ac')
            assert b'HATA' not in ac, ac[-300:]
        beklenen = model(gen, yuk)
        govde = beklenen[:gen*(yuk-24)*3]
        hazir = f'MASAUSTU HAZIR {gen}x{yuk}\n'.encode()
        s.bekle(hazir, sure=45)
        # Hazır anındaki ilk örnek. Yeniden deneyerek erken bildirimi gizleme.
        q.call('stop')
        try:
            veri = ekran(q, d, gen, yuk)
        finally:
            q.call('cont')
        assert veri.startswith(govde), 'hazır anında eksik masaüstü'
        cubuk = beklenen[len(govde):]
        for y in range(24):
            i = y*gen*3
            assert veri[len(govde)+i:len(govde)+i+576] == cubuk[i:i+576], ('çubuk', y)
        print(c, kip, 'ilk kare ve hazır OK', flush=True)
        ilk = s.komut('echo tek')
        assert b'MASAUSTU HAZIR' not in ilk
        karsilastir(ilk, veri, beklenen, gen, yuk)
        ikinci = s.komut('ekran ozet')
        karsilastir(ikinci, ekran(q, d, gen, yuk), beklenen, gen, yuk)
        if kip in ('oto', 'temel'):
            # Günlüğün hazır, yasak ve sıra kuralları korunur. Dört bölgeyi
            # aynı bağımsız rasterden, seri veri okunmadan önce üret.
            satirlar = masaustu_denetle.TABLO.read_text(encoding='utf-8').splitlines()
            hedef = ozetler(beklenen, gen, yuk, pencere(gen, yuk))
            for i, satir in enumerate(hedef, 3):
                assert satirlar[i].startswith('^EKRAN OZET ')
                satirlar[i] = '^'+satir.decode()+'$\t'+satirlar[i].split('\t', 1)[1]
            yol = d/'bolgeler.tsv'
            yol.write_text('\n'.join(satirlar)+'\n', encoding='utf-8', newline='')
        if kip == 'oto':
            with patch.object(masaustu_denetle, 'TABLO', yol):
                rapor = masaustu_denetle.incele(d/'seri.jsonl', qemu=True)
            assert not rapor.eksik and not rapor.yasak, rapor.ozet()
            print(c, 'H6 PXE', rapor.ozet(), flush=True)
        print(c, kip, 'iki istek, dört bölge, üç kaynak OK', flush=True)
        if kip == 'temel':
            def hazir_kare():
                return durgun(bellek, lambda *_: ekran(q, d, gen, yuk))
            oturum_olc(s, hazir_kare, bellek, simgeler(w/'masa.elf'), govde,
                       int(os.environ.get('SURE_DK', '0')))
            acik = bellek_olc(bellek, simgeler(w/'masa.elf'))
            _, kalan = cerceveler(bellek)
            assert acik.kullanici_heap > 0 and 0 < kalan < bos, (acik, kalan, bos)
        if kip in DAYANIM:
            dongu(s, lambda: ekran(q, d, gen, yuk), Bellek(w, q), w/'masa.elf', 8*3600 if kip == 'uzun' else 0)
        ozet = None
        if kip in ('dolu', 'oto'):
            def oku_kare():
                return ekran(q, d, gen, yuk)
            if kip == 'dolu':
                # USB kolu aynı anda çalışır. QMP ölçüm dosyasını paylaşma.
                bellek = Bellek(w, q)
                bellek.yol = d/'ornek.bin'
                gecis(s, oku_kare, bellek, w/'masa.elf')
                kayit(s, oku_kare)
            ozet = tur(s, oku_kare, Usb(w, q) if kip == 'oto' else None)
        # Komut kabulü ve sürecin kapanarak konsolu geri vermesi ayrı olaylar.
        assert b'HATA' not in s.komut('masaustu kapat')
        cikis = s.bekle(sure=30)
        assert b'\ntamam\n' in s.komut('echo tamam')
        if kip == 'temel':
            assert b'cikis=0]\n' in cikis, cikis[-240:]
            son = bellek_olc(bellek)
            son_harita, iade = cerceveler(bellek)
            assert son.kullanici_heap == taban.kullanici_heap == 0
            assert son_harita == ilk_harita and iade == bos, (bos, kalan, iade)
            omur86.kabuk(s, bellek)
            with patch.object(masaustu_denetle, 'TABLO', yol):
                gunluk(d/'seri.jsonl')
            print('H6 boş çerçeve', bos, kalan, iade, 'kullanıcı bayt', 0, acik.kullanici_heap, 0)
        return ozet


def kos(c, kip=None):
    with TemporaryDirectory(dir='build', prefix='masa76-') as tmp:
        w = Path(tmp)/c
        hazirla(w, c)
        if kip:
            return olc(w, c, kip)
        with ThreadPoolExecutor(2) as havuz:
            kipler = ('oto', 'dolu', 'degisti', 'imza', 'bos', 'kucuk', 'orta')
            usb, kayitli, *_ = havuz.map(lambda kip: olc(w, c, kip), kipler)
            assert usb and usb == kayitli, (usb, kayitli)
            print(c, len(usb), 'adımda USB ve seri özetler aynı', flush=True)
            return usb


if __name__ == '__main__':
    import argparse
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--kip', choices=['temel', *DAYANIM])
    a = p.parse_args()
    if not a.kip:
        from masa_adim import dene
        from masa_kuyruk import dene as kuyruk
        dene()
        kuyruk()
    kos('codegen', a.kip)
