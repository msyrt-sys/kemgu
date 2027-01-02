"""Yalnız geçici CAT kopyalarında değişiklik yap. Derleme hatası kanıt değildir."""
from pathlib import Path
from tempfile import TemporaryDirectory
import sys

from ag_arm_derle import derle as cekirdek
from arm_ramfb_kahin import kabuk_ac
from dalga43_arm import veri_fat, AG, EK, tus
from bekle import bekle
from smp_kahin import sayac, semboller
from program103 import arm_etkilesim
from oturum104 import disk_kur, kayit
from arm_kabuk_parite import ISTEM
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
    disk = disk_kur(w, veri)
    with kabuk_ac(w/'vm', img, True, disk=disk, ek=('-no-reboot',)) as (c, _, _):
        c.komut('baslat ayar104', b'')
        durum = c.komut('sonuc')
        assert durum == f'{kod}\n'.encode(), (durum, kod)
    if kod == 0:
        fat = veri_fat(disk)
        fat.verify_info()
        assert ayar_dosyasi(fat, 'erisim') == YENI
        assert ayar_dosyasi(fat, 'ekran') == bytes([75, 12])
    print('Ayar ABI çıkışı', kod, flush=True)


def ag_dene(w, img, elf, kod):
    with kabuk_ac(w/'ag', img, dosyalar={'bin': {elf.name: elf.read_bytes()}},
                  ag=AG, ek=('-no-reboot',)) as (c, _, _):
        c.komut('baslat ag104 kapat', b'')
        c.komut('sonuc', f'{kod}\n'.encode())
    print('Soket ABI çıkışı', kod, flush=True)


def girdi_dene(w, img, veri, ad, kod):
    with kabuk_ac(w/ad, img, True, dosyalar=veri, ek=(*EK, '-no-reboot')) as (c, q, _):
        if ad == 'ekranden':
            b = arm_etkilesim(c, q, w, img, ad)
            assert b == b'EKRAN_HAZIR\n', (b, c.komut('sonuc'))
        else:
            c.yaz(b'baslat ayar104 meta\n')
            sim = semboller(img.with_suffix('.elf'))

            def hazir():
                tablo = sayac(q, w, sim['ael_isler'])
                r = tablo and sayac(q, w, tablo)
                return r and sayac(q, w, r+72) == 55

            bekle('Meta tuşu', hazir, surec=c.surec)
            tus(q, 'meta_l')
            tus(q, 'meta_r')
            c.bekle(ISTEM)
        c.komut('sonuc', f'{kod}\n'.encode())
    print(ad, 'girdi çıkışı', kod, flush=True)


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
            disk = disk_kur(w, veri)
            with kabuk_ac(w/'ilk', kes, True, disk=disk, ek=('-no-reboot',)) as (c, _, _):
                c.yaz(b'baslat ayar104\n')
                for adim in range(i+1):
                    c.bekle(f'KES104 {adim}\n'.encode())
                    if adim < i:
                        c.yaz(b' ')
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
            ('(*e).parlaklik=a;', '(*e).parlaklik=100;', 12),
            ('sure!=60 ve sure!=12 ve sure!=3 ve sure!=1', 'sure<0', 7),
            ('n==0 ve (p<0 veya p>1)', 'n==0 ve (p<0 veya p>2)', 4),
            ('ver kv_masa_kaydet(b,b.disk.kok,a,c,d);',
             'eğer a==0 ve d==3 ve c>1 { ver -95; } ver kv_masa_kaydet(b,b.disk.kok,a,c,d);', 9)]:
        with TemporaryDirectory(dir=kok) as td:
            w = Path(td)
            dene(w, imaj(w, degistir(kod, eski, yeni), derleyici), veri, rc)
            print('Sabotaj yakalandı', eski, flush=True)

    ag = kok/'ag104.elf'
    derle(derleyici, Path('tests/qemu/ag104.kem'), ag, arm=True)
    ag_dene(kok, ana, ag, 0)
    for eski, yeni, rc in [
            ('kayit.port=port; kayit.durum=3;', 'kayit.port=port+1; kayit.durum=3;', 8),
            ('kg_yaz64(k+AV_FD,0); av_tcp_birak(k);', 'kg_yaz64(k+AV_FD,0);', 13)]:
        with TemporaryDirectory(dir=kok) as td:
            w = Path(td)
            ag_dene(w, imaj(w, degistir(kod, eski, yeni), derleyici), ag, rc)
            print('Sabotaj yakalandı', eski, flush=True)

    ekran = kok/'ekranden.elf'
    derle(derleyici, Path('test/kullanici/ekranden.kem'), ekran, arm=True)
    veri['bin'][ekran.name] = ekran.read_bytes()
    for ad, eski, yeni, rc in [
            ('meta', 'kod=kod-256;', 'kod=kod-257;', 14),
            ('ekranden', 'tablet.son_x=(e.gen/2) olarak tam32;', 'tablet.son_x=0;', 5)]:
        girdi_dene(kok, ana, veri, ad, 0)
        with TemporaryDirectory(dir=kok) as td:
            w = Path(td)
            girdi_dene(w, imaj(w, degistir(kod, eski, yeni), derleyici), veri, ad, rc)
            print('Sabotaj yakalandı', eski, flush=True)

    # Otomatik başlangıç devre dışı kalırsa aynı disk doğrudan seri isteme döner.
    masa = kok/'masaustu.elf'
    derle(derleyici, Path('test/kullanici/masaustu.kem'), masa, arm=True)
    giris = kok/'giris'
    giris.mkdir()
    disk = disk_kur(giris, {'bin': {masa.name: masa.read_bytes()},
                          'ayarlar': {'sistem.cfg': b'ekran=1280x800\n'},
                          'sistem': {'kullanicilar': kayit('ada', 1000, 42, 'deneme43')}})
    eski = 'eğer grafik ve arf_ilk_esp(d)>=0 ve av_elf_var'
    with TemporaryDirectory(dir=kok) as td:
        w = Path(td)
        img = imaj(w, degistir(kod, eski, 'eğer yanlış ve arf_ilk_esp(d)>=0 ve av_elf_var'), derleyici)
        with kabuk_ac(w/'vm', img, True, disk=disk, ek=(*EK, '-no-reboot')) as (c, _, _):
            c.yaz(b'giris ada\n')
            c.bekle(b'PAROLA\n')
            c.yaz(b'deneme43\n')
            assert b'GIRIS ada\n' in c.bekle(ISTEM)
            c.komut('echo seri', b'seri\n')
            print('Otomatik başlangıç sabotajı yakalandı')


if __name__ == '__main__':
    with TemporaryDirectory(dir='build', prefix='s104-') as tmp:
        kos(Path(tmp).resolve(), sys.argv[1])
