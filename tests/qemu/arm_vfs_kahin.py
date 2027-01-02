"""[D-1813..D-1815] ARM64 borusu, yazma akışı ve `ayir`: üretim çekirdeği, gerçek programlar, gerçek disk.

Boruda yazan program `kedi` ve `bul`dur. Okuyan 400 ms uyur, sonra 700 baytlık parçalarla okur. Beklenen çıktı
konakta hesaplanır. Her bozma TEK onarımı eski hâline getirir ve adı verilen denetimi kırmızıya çevirmelidir.

  arm_vfs_kahin.py [--bozma ad | --bozmasiz] [--imaj yol] [--derleyici yol]
"""
import argparse
from pathlib import Path
import re
import shutil
import sys

from ag_arm_derle import derle as cekirdek
from arm_ramfb_kahin import kabuk_ac
from bekle import BeklemeAsimi, bekle
from calisma_dizini import calisma_dizini
from dalga12_imaj import DATA
from dalga43_arm import veri_fat
from dalga31_arm_kullanici_kahin import ext2_imaj
from surec_elf import derle

METIN = ''.join(f'{i} kemgu satırı {"ab" * (i % 23)}\n' for i in range(1, 700)).encode()
BORU_YENI = 'eğer bos==0 veya (yaz ve n<=AFD_BORU_BOY ve bos<n) {'
BORU_ESKI = 'eğer bos==0 {'
KEDI = ('test/kullanici/kedi.kem', 'kag_hepsini_yaz(1,p,n) != n', 'sis_yaz(1,p,n) != n')
BUL = ('test/kullanici/bul.kem', 'kag_hepsini_yaz(1,satir,boy) != boy', 'sis_yaz(1,satir,boy) != boy')
# ad: (kırmızıya dönmesi gereken denetim, çekirdek değişimleri, program değişimleri)
BOZMA = {
    'boru': ('parca', [(BORU_YENI, BORU_ESKI)], []),
    'boru-kedi': ('kedi', [(BORU_YENI, BORU_ESKI)], [KEDI]),
    'boru-bul': ('bul', [(BORU_YENI, BORU_ESKI)], [BUL]),
    'sira': ('hiz', [('    eğer bekledi==0 ve kg_oku64(d+AEL_BEKLER)!=0 { kbk_is=kbk_is+1; }\n', '')], []),
    'sona': ('sona', [('    değilse eğer nereden==2 {\n        eşleş afd_bilgi', '    eğer nereden==2 {\n        eşleş afd_bilgi')], []),
    # Eski kod kökü de kaldırıyordu: kabuk biter, makine durur ve istem gelmez.
    'ayir': ('donma', [('ver av_ayir_hedef(d,arg);', 'av_ayir(d); ver tamam(doğru);')], []),
    'ayir-acik': ('mesgul', [('            eğer yer==i { ver yanlış; }\n', '')], []),
    'ayir-sira': ('kayan', [('            eğer kaydir ve yer>i { kg_yaz64(s+16,yer-1); }\n', '')], []),
}


def ozet(b):
    h = 0
    for x in b:
        h = (h * 31 + x) % 1000000007
    return h


def boz(metin, ciftler, ad):
    for eski, yeni in ciftler:
        if metin.count(eski) != 1:
            sys.exit(f'KIRMIZI: {ad} bozması uygulanamadı ({metin.count(eski)} eşleşme): {eski!r}')
        metin = metin.replace(eski, yeni)
    return metin


def programlar(w, derleyici, degisim=()):
    disk = {}
    for yol in ('tests/qemu/uygulama/arm_akis.kem', 'test/kullanici/kedi.kem', 'test/kullanici/bul.kem'):
        kaynak = Path(yol)
        for p, eski, yeni in degisim:
            if p == yol:
                kaynak = w / Path(yol).name
                kaynak.write_text(boz(Path(yol).read_text(encoding='utf-8'), [(eski, yeni)], yol), encoding='utf-8')
        elf = w / (Path(yol).stem + '.elf')
        derle(derleyici, kaynak, elf, arm=True)
        disk[elf.name] = elf.read_bytes()
    return disk


def denetimler(c, disk):
    """(ad, gelen, beklenen) üretir. Gelmeyen istem BeklemeAsimi ile biter."""
    def aa(satir):
        return dict((a.decode(), int(v)) for a, v in re.findall(rb'^AA (\w+) (-?\d+)$', c.komut('baslat arm_akis '+satir, sure=60), re.M))

    def hata(satir):
        return c.komut(satir).decode()

    yield 'parca', aa('parca'), dict(
        adet=136, dolu=-11, sigan=16, bir=-11, oku=29, dar=-11, tam=29, bosalt=4096, bos=-11,
        sayfa=4096, sayfaoku=4096, buyuk=4096, buyukoku=4096, okuyansiz=-32)
    yield 'kedi', aa('akit /ev/bin/kedi.elf /ev/veri/metin.txt'), dict(toplam=len(METIN), ozet=ozet(METIN), durum=0, cikis=0)
    bul = b''.join(f'{i}:'.encode() + s + b'\n' for i, s in enumerate(METIN.splitlines(), 1) if b'kemgu' in s)
    assert len(bul) > 8192
    yield 'bul', aa('akit /ev/bin/bul.elf kemgu /ev/veri/metin.txt'), dict(toplam=len(bul), ozet=ozet(bul), durum=0, cikis=0)
    # Okuyan giderse bekleyen yazan uyanır ve kendi hata koduyla çıkar.
    yield 'kedikapat', aa('kapat /ev/bin/kedi.elf /ev/veri/metin.txt'), dict(toplam=0, ozet=0, durum=0, cikis=5)
    yield 'bulkapat', aa('kapat /ev/bin/bul.elf kemgu /ev/veri/metin.txt'), dict(toplam=0, ozet=0, durum=0, cikis=2)
    # 500 kısa yazı: her biri okuyanı uyandırır. Çekirdek hazır çocuk varken uyursa yazı başına bir tık (10 ms) gider.
    v = aa('hiz')
    print('  hiz', v, flush=True)
    yield 'hiz', (v.get('okunan'), 0 <= v.get('tik', -1) < 250 or v), (500, True)
    yield 'sona', aa('sona /ev/akis.bin'), dict(
        akis=0, ilk=1000, son=1000, ek=1, geri=1000, simdi=1000, ustune=1, eksi=-22, bas=0, bitir=0, diskson=1001, kapat=0)
    yield 'akisdosya', veri_fat(disk).get('/akis.bin'), b'A'*1000 + b'C'

    yok = 'HATA baglama noktasi bulunamadi\n'
    for ad, no in (('bir', 3), ('iki', 4), ('uc', 5)):
        yield 'bagla', hata(f'bagla ext2 virtio0p{no} /mnt/{ad}'), ''
    for ad in ('/mnt/yok', 'olmayan', '/', '/ev', '/diskler/virtio0p2', '/mnt/bir/kapali', '/mnt/agram'):
        yield 'bilinmeyen', (hata('ayir '+ad), hata('cat /mnt/bir/sahip'), hata('cat /ev/veri/is.txt')), (yok, 'sahip\n', 'duruyor\n')
    # Açık dosyası olan bağ kalkmaz. Ondan önceki bağ kalkınca açık dosya kendi bölümünde kalır.
    c.komut('baslat arm_akis tut /mnt/iki/sahip &')
    bekle('açık dosya', lambda: c.komut('cat /ev/tutuyor.txt'), lambda b: b == b'evet\n', sure=30)
    yield 'mesgul', (hata('ayir /mnt/iki'), hata('cat /mnt/iki/sahip')), ('HATA baglama noktasi mesgul\n', 'sahip\n')
    yield 'biri', (hata('cd /mnt/bir/kapali'), hata('ayir /mnt/bir'), hata('pwd')), ('', '', '/\n')
    yield 'kalkan', (hata('ayir /mnt/bir'), hata('cat /mnt/uc/sahip'), hata('cat /ev/veri/is.txt')), (yok, 'sahip\n', 'duruyor\n')
    yield 'kayan', (hata('ayir /mnt/iki'), hata('ayir /mnt/uc')), ('HATA baglama noktasi mesgul\n', '')
    yield 'yeniden', (hata('bagla ext2 virtio0p3 /mnt/bir'), hata('cat /mnt/bir/grup')), ('', 'grup\n')


def kos(w, imaj, elfler):
    """Kusurlu denetimlerin sıralı listesi."""
    ext = ext2_imaj(w)
    kotu = []
    with kabuk_ac(w/'vm', imaj, dosyalar={'bin': elfler, 'veri': {'metin.txt': METIN, 'is.txt': b'duruyor\n'}},
                  bolumler=tuple((ext, 0, DATA) for _ in range(3)), ek=('-no-reboot',)) as (c, _, _):
        try:
            son = ''
            for ad, gelen, beklenen in denetimler(c, w/'vm/disk.img'):
                son = ad
                if gelen != beklenen:
                    kotu.append((ad, gelen, beklenen))
        except (BeklemeAsimi, AssertionError) as h:
            kotu.append(('donma', f'{son} ardından: {str(h)[:300]}', ''))
    return kotu


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('--bozma', nargs='+', choices=BOZMA)
    a.add_argument('--bozmasiz', action='store_true')
    a.add_argument('--imaj', default='build/kem_os.img')
    a.add_argument('--derleyici', default='build/codegen')
    v = a.parse_args()
    if not shutil.which('qemu-system-aarch64'):
        print('ATLANDI (qemu-system-aarch64 yok): ARM64 borusu ve ayir')
        return
    turlar = v.bozma or [None, *(() if v.bozmasiz else BOZMA)]
    basarisiz = 0
    for bozma in turlar:
        with calisma_dizini(prefix='arm-vfs-') as td:
            w = Path(td).resolve()
            hedef, cek, prog = BOZMA.get(bozma, (None, (), ()))
            imaj = Path(v.imaj).resolve()
            if cek:
                kaynak = w/'comb.kem'
                kaynak.write_text(boz(Path('build/kem_os_comb.kem').read_text(encoding='utf-8'), cek, bozma), encoding='utf-8')
                imaj = cekirdek(w/'cekirdek', v.derleyici, kaynak)
            kotu = kos(w, imaj, programlar(w, v.derleyici, prog))
        if bozma is None:
            for x in kotu:
                print('  KUSUR', *x, flush=True)
            if kotu:
                sys.exit('KIRMIZI: ARM64 borusu ve ayir')
            print('  sağlam: kusur yok', flush=True)
            continue
        tuttu = any(x[0] == hedef for x in kotu)
        print(f"  bozma {bozma}: {hedef} {'kırmızı' if tuttu else 'YEŞİL KALDI'} {sorted({x[0] for x in kotu})}", flush=True)
        basarisiz += not tuttu
    if basarisiz:
        sys.exit(f'=== ARM64 borusu ve ayir: BAŞARISIZ ({basarisiz}) ===')
    print('=== ARM64 borusu ve ayir: geçti ===')


if __name__ == '__main__':
    main()
