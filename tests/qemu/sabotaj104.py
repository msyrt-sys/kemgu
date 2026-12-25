"""Yalnız geçici CAT kopyalarında değişiklik yap. Derleme hatası kanıt değildir."""
from pathlib import Path
from tempfile import TemporaryDirectory
import sys

from ag_arm_derle import derle as cekirdek
from arm_ramfb_kahin import kabuk_ac
from dalga43_arm import veri_fat
from dalga43_masaustu import ayar_dosyasi
from surec_elf import derle

ESKI, YENI = b'11\neski', b'20\n'
ASAMA = '        eğer yazildi ve vblk_flush(base)!=0 { ver hata("FAT32 flush"); }'
DUR = '''
        güvensiz {
            eğer deneme104 {
                uart_satir(kd_tamsayi("KES104",asama olarak tam64));
                iken arm_seri_oku(kmmu_uart_taban())<0 { }
            }
        }'''


def degistir(s, eski, yeni):
    assert eski != yeni and s.count(eski) == 1, eski
    return s.replace(eski, yeni)


def imaj(w, kod, derleyici):
    kaynak = w/'gecici.kem'
    kaynak.write_text(kod, encoding='utf-8')
    return cekirdek(w, Path(derleyici), kaynak)


def dene(w, img, veri, kod=0):
    with kabuk_ac(w/'vm', img, True, dosyalar=veri, ek=('-no-reboot',)) as (c, _, _):
        c.komut('baslat ayar104', b'')
        durum = c.komut('sonuc')
        assert durum == f'{kod}\n'.encode(), (durum, kod)
    if kod == 0:
        fat = veri_fat(w/'vm/disk.img')
        fat.verify_info()
        assert ayar_dosyasi(fat, 'erisim') == YENI
        assert ayar_dosyasi(fat, 'ekran') == bytes([75, 12])
    print('Ayar ABI çıkışı', kod, flush=True)


def kos(kok, derleyici):
    elf = kok/'ayar104.elf'
    derle(derleyici, Path('tests/qemu/ayar104.kem'), elf, arm=True)
    veri = {'bin': {elf.name: elf.read_bytes()}, 'ayarlar': {'erisim': ESKI}}
    ana = Path('build/kem_os.img').resolve()
    dene(kok, ana, veri)
    kod = Path('build/kem_os_comb.kem').read_text(encoding='utf-8')
    # Ekran kaydından sonraki erişim kaydının dört kalıcılık sınırında kes.
    hedef = '    eşleş kd_kayit_yaz(&değişken b.disk,y,x) { hata(e)=>{ver ksv_hata(e);} tamam(v)=>{} }\n    ver kv_masa_esitle(b);'
    deney = degistir(kod, hedef, '    güvensiz { deneme104=tur==0; }\n'+hedef)
    deney = degistir(deney, ASAMA, ASAMA+DUR)+'\nküresel değişken deneme104: mantıksal=yanlış;\n'
    kes = imaj(kok, deney, derleyici)
    gorulen = set()
    for i in range(4):
        with TemporaryDirectory(dir=kok) as td:
            w = Path(td)
            with kabuk_ac(w/'ilk', kes, True, dosyalar=veri, ek=('-no-reboot',)) as (c, _, _):
                c.yaz(b'baslat ayar104\n')
                for adim in range(i+1):
                    c.bekle(f'KES104 {adim}\n'.encode())
                    if adim < i:
                        c.yaz(b' ')
            disk = w/'ilk/disk.img'
            with kabuk_ac(w/'son', ana, disk=disk, ek=('-no-reboot',)) as (c, _, _):
                ham = c.komut('cat /ayarlar/erisim')
                assert b'ARM FSCK onarilan' in c.seri.read_bytes()
            fat = veri_fat(disk)
            fat.verify_info()
            asil = ayar_dosyasi(fat, 'erisim')
            assert asil in (ESKI, YENI) and ham == asil.rstrip(b'\n')+b'\n', (i, asil, ham)
            gorulen.add(asil)
            print('Kesinti', i, asil, flush=True)
    assert gorulen == {ESKI, YENI}
    for eski, yeni, rc in [
            ('sure!=60 ve sure!=12 ve sure!=3 ve sure!=1', 'sure<0', 7),
            ('n==0 ve (p<0 veya p>1)', 'n==0 ve (p<0 veya p>2)', 4),
            ('ver kv_masa_kaydet(b,b.disk.kok,a,c,d);',
             'eğer a==0 ve d==3 ve c>1 { ver -95; } ver kv_masa_kaydet(b,b.disk.kok,a,c,d);', 9)]:
        with TemporaryDirectory(dir=kok) as td:
            w = Path(td)
            dene(w, imaj(w, degistir(kod, eski, yeni), derleyici), veri, rc)
            print('Sabotaj yakalandı', eski, flush=True)


if __name__ == '__main__':
    with TemporaryDirectory(dir='build', prefix='s104-') as tmp:
        kos(Path(tmp).resolve(), sys.argv[1])
