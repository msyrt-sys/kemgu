"""Kurulu ARM diskinde girişten EL0 masaüstüne ve seri kabuğa dönüş."""
from functools import partial
from pathlib import Path
from tempfile import TemporaryDirectory
import shutil
import sys

from arm_ramfb_kahin import kabuk_ac
from arm_kabuk_parite import ISTEM
from dalga12_imaj import DATA, ESP, gpt
from dalga31_arm_kullanici_kahin import kayit, parola_yurut
from dalga43_arm import EK, git, sol, veri_fat
from dalga43_masaustu import ayar_dosyasi
from masa100 import hucre, ODAK, pencere, terminal, ekran_denetle, menu
from masa103 import Masa, pencere as isindir
from smp_kahin import sayac
from bekle import bekle
from masa_eslik import kilit_kontrol
from surec_elf import derle
from surec_imaj import kurulu_esp, dosyali_fat


class Tablet(Masa):
    def hazir(self):
        assert self.bos() < 3584
        r = sayac(self.q, self.w, sayac(self.q, self.w, self.sim['ael_isler']))
        bekle('Olay bekleme', lambda: sayac(self.q, self.w, r+72), lambda n: n == 66, surec=self.p)

    def surukle(self, x, y, sx, sy):
        git(self.q, x, y, 1280, 800)
        sol(self.q, True)
        git(self.q, sx, sy, 1280, 800)
        sol(self.q, False)
        git(self.q, 1180, 640, 1280, 800)

    def bos_cerceve(self):
        return self.bos()


def disk_kur(w, dosya):
    esp, veri, disk = (w/ad for ad in ('esp.fat', 'veri.fat', 'disk.img'))
    dosyali_fat(esp, {})
    dosyali_fat(veri, dosya)
    e, _ = gpt(disk, [(esp, 0, ESP), (veri, 0, DATA)])
    kurulu_esp(e)
    return disk


def giris(w, img, elf):
    veri = {'bin': {elf.name: elf.read_bytes()}, 'ayarlar': {'sistem.cfg': b'ekran=1280x800\n'},
            'sistem': {'kullanicilar': kayit('ada', 1000, 42, 'deneme43')}}
    disk = disk_kur(w, veri)
    with kabuk_ac(w/'ilk', img, True, disk=disk, ek=(*EK, '-no-reboot')) as (s, q, _):
        s.komut('echo kapali', b'HATA giris gerekli\n')
        s.yaz(b'giris ada\n')
        s.bekle(b'PAROLA\n')
        s.yaz(b'deneme43\n')
        c = Tablet(w, s, q, img)
        hucre(c, 72, 68, 'Terminal 1', arka=ODAK)
        c.hazir()
        kilit_kontrol(c.vurus, partial(hucre, c))
        c.input('yanlis43')
        hucre(c, 32, 80, 'Parola yanlış', arka=0x384c65)
        c.input('deneme43')
        hucre(c, 72, 68, 'Terminal 1', arka=ODAK)
        c.vurus('esc')
        s.bekle(ISTEM)
        s.komut('echo seri', b'seri\n')
        assert c.bos() == 3584
    with kabuk_ac(w/'seri', img, disk=disk, ek=('-no-reboot',)) as (s, _, _):
        parola_yurut(s, 'giris ada', 'deneme43', b'GIRIS ada\n')
        s.komut('echo seri', b'seri\n')
    print('Kurulu ARM64 giriş, kilit, seri kabuk OK')


def ekran(w, img, elf):
    veri = {'bin': {elf.name: elf.read_bytes()},
            'ayarlar': {'sistem.cfg': b'ekran=1280x800\ntekrar_gecikme=200\n',
                        'ekran': bytes([75, 0])}}
    disk = w/'ilk/disk.img'
    for tur in range(2):
        with kabuk_ac(w/('ikinci' if tur else 'ilk'), img, True, dosyalar=veri,
                      disk=disk if tur else None, ek=(*EK, '-no-reboot')) as (s, q, _):
            c = Tablet(w, s, q, img)
            s.yaz(b'baslat masaustu oturum\n')
            if not tur:
                hucre(c, 72, 68, 'Terminal 1', arka=ODAK)
                c.hazir()
            ekran_denetle(c, tur, lambda c: menu(c, 'Ayarlar', 4), Tablet.tikla)
            c.vurus('esc')
            s.bekle(ISTEM)
            s.komut('sonuc', b'0\n')
            assert c.bos() == 3584
        fat = veri_fat(disk)
        fat.verify_info()
        assert ayar_dosyasi(fat, 'ekran') == bytes([75, 1 if tur else 12])
        assert b'tekrar_hizi=25\n' in ayar_dosyasi(fat, 'sistem.cfg')
        print('ARM ekran ve tekrar ayarları OK', tur+1)


def kos(w, derleyici, ad, img):
    elf = w/'masaustu.elf'
    derle(derleyici, Path('test/kullanici/masaustu.kem'), elf, arm=True)
    if ad == 'ekran':
        return ekran(w, img, elf)
    if ad == 'giris':
        return giris(w, img, elf)
    veri = {'bin': {elf.name: elf.read_bytes()}, 'ayarlar': {'sistem.cfg': b'ekran=1280x800\n'}}
    if ad == 'terminal':
        shutil.copyfile('tests/drivers/ekran/dalga36_terminal_konuk.kem.in', w/'tarih.kem')
        veri[''] = {}
        for kaynak, hedef in [(w/'tarih.kem', 'tarih.elf'), (Path('test/kullanici/dalga43_gorev_yuku.kem'), 'yuk.elf')]:
            derle(derleyici, kaynak, w/hedef, arm=True)
            veri[''][hedef] = (w/hedef).read_bytes()
    with kabuk_ac(w/'vm', img, True, dosyalar=veri, ek=(*EK, '-no-reboot')) as (s, q, _):
        c = Tablet(w, s, q, img)
        s.yaz(b'baslat masaustu oturum\n')
        hucre(c, 72, 68, 'Terminal 1', arka=ODAK)
        c.hazir()
        if ad == 'pencere':
            # Dalga 103 ile aynı ilk dokunma turu. Sonra dalga 100'ün
            # fare ve yüz aç-kapat ölçümünü hiç değiştirmeden yürüt.
            isindir(c, 0)
            pencere(c, tikla=Tablet.tikla, surukle=Tablet.surukle)
        else:
            terminal(c, surukle=Tablet.surukle, mimari='ARM64')
        c.vurus('esc')
        s.bekle(ISTEM)
        s.komut('sonuc', b'0\n')
        assert c.bos() == 3584
    print('EL0', ad, 'OK')


if __name__ == '__main__':
    for ad in sys.argv[2:] or ('giris', 'pencere', 'terminal', 'ekran'):
        with TemporaryDirectory(dir='build', prefix='o104-') as tmp:
            kos(Path(tmp).resolve(), sys.argv[1], ad, Path('build/kem_os.img').resolve())
