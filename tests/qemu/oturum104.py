"""Kurulu ARM diskinde girişten EL0 masaüstüne ve seri kabuğa dönüş."""
import gorunum139
from functools import partial
from pathlib import Path
from tempfile import TemporaryDirectory
from time import sleep
import shutil
import sys

from arm_ramfb_kahin import kabuk_ac
from arm_kabuk_parite import ISTEM
from dalga12_imaj import DATA, ESP, gpt
from dalga51_arm import efi_stub_derle
from fat_yazici import bolum
from uefi_imaj import hazirla_uefi
from dalga31_arm_kullanici_kahin import kayit, parola_yurut
from dalga43_arm import EK, git, sol, veri_fat
from dalga43_masaustu import ayar_dosyasi
from masa100 import (hucre, ODAK, pencere, pencere_girdileri, terminal, ekran_denetle, menu, dosyalar, duzenle,
                     resim, dogrula, KAYNAK, TR, PNG, BOZUK, jpeg)
from masa103 import Masa, pencere as isindir
from uefi_kabuk_kahin import keys
from smp_kahin import bellek, sayac
from struct import unpack, unpack_from
from bekle import bekle
from masa_eslik import kilit_kontrol
from surec_elf import derle
from surec_imaj import kurulu_esp, dosyali_fat


def klavye_bos(veri):
    # avt_kuyruk için avail+2, used+2 ve avk_topla için gelen/giden.
    # Tek QMP okuması. 64 tanıtıcının hepsi geri sunulmuş olmalı.
    hazir, = unpack_from('<H', veri, 2)
    gelen, = unpack_from('<H', veri, 258)
    yaz, oku, kayip = unpack_from('<QQQ', veri, 2048)
    assert kayip == 0, ('klavye kaybı', kayip)
    return (hazir - gelen) % 65536 == 64 and yaz == oku


class Tablet(Masa):
    def vurus(self, ad, *ek):
        # Bir önceki vuruş tüketilmeden yeni bas/bırak dizisi gönderme.
        # ESC kuyruğu kapatabilir, bu yüzden yeni girdiden önce bak.
        def bos_mu():
            sahip = sayac(self.q, self.w, self.sim['avk_sahip'])
            if not sahip:
                return False
            dma = (sahip + 4095) & -4096
            return klavye_bos(bellek(self.q, self.w, dma + 1024, 2072))

        bekle('Virtio klavye tüketimi', bos_mu, aralik=.001, surec=self.p)
        super().vurus(ad, *ek)

    def kilit_girdisi(self, metin):
        # Virtio iadeleri çizimden önce gelir. Her karakteri, bir sonraki
        # boş hücreyle birlikte görmeden yeni tuş gönderme.
        for i, harf in enumerate(metin, 1):
            ad, buyuk = keys(harf)
            self.vurus(ad, 'shift' if buyuk else None)
            hucre(self, 32, 64, '*' * i + ' ', arka=gorunum139.PNC_ODAK)
        self.vurus('ret')

    def hazir(self):
        assert self.bos() < 3584
        # PID ile dönen yuvayı bul. Önceki ELF kapandıktan sonra ilk
        # hücre boş kalabilir. Tek masaüstünün olay çağrısını bekle.
        tablo = sayac(self.q, self.w, self.sim['ael_isler'])
        def hazir_mi():
            isler = [r for r in unpack('<8Q', bellek(self.q, self.w, tablo, 64)) if r]
            return len(isler) == 1 and sayac(self.q, self.w, isler[0]+72) == 66
        bekle('Olay bekleme', hazir_mi, surec=self.p)

    def surukle(self, x, y, sx, sy):
        git(self.q, x, y, 1280, 800)
        sol(self.q, True)
        git(self.q, sx, sy, 1280, 800)
        sol(self.q, False)
        git(self.q, 1180, 640, 1280, 800)

    def bos_cerceve(self):
        return self.bos()


def disk_kur(w, dosya, *, yonetici=False):
    esp, veri, disk = (w/ad for ad in ('esp.fat', 'veri.fat', 'disk.img'))
    if yonetici:
        # Tamamlanmış kurulumun EFI ayarı ve gerçek giriş kaydı.
        ham = w/'efi.img'
        hazirla_uefi(ham, efi_stub_derle(w), Path('build/kem_os.elf'),
                     tani_ayar=b'cekirdek_yuvasi=otomatik\n')
        esp.write_bytes(bolum(ham))
        dosya = {**dosya, 'sistem': {'kullanicilar': kayit('yon', 0, 0, 'deneme43')}}
    else:
        dosyali_fat(esp, {})
    dosyali_fat(veri, dosya)
    e, _ = gpt(disk, [(esp, 0, ESP), (veri, 0, DATA)])
    kurulu_esp(e)
    return disk


def yonetici_giris(s):
    s.yaz(b'giris yon\n')
    s.bekle(b'PAROLA\n')
    s.yaz(b'deneme43\n')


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
        hucre(c, *gorunum139.baslik(), 'Terminal 1', arka=ODAK)
        c.hazir()
        kilit_kontrol(c.vurus, partial(hucre, c))
        c.kilit_girdisi('yanlis43')
        hucre(c, 32, 80, 'Parola yanlış', arka=0x384c65)
        c.kilit_girdisi('deneme43')
        hucre(c, *gorunum139.baslik(), 'Terminal 1', arka=ODAK)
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
    disk = disk_kur(w, veri, yonetici=True)
    for tur in range(2):
        with kabuk_ac(w/('ikinci' if tur else 'ilk'), img, True, dosyalar=veri,
                      disk=disk, ek=(*EK, '-no-reboot')) as (s, q, _):
            c = Tablet(w, s, q, img)
            yonetici_giris(s)
            if not tur:
                hucre(c, *gorunum139.baslik(), 'Terminal 1', arka=ODAK)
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


def kos(w, derleyici, ad, img, *, sure=0):
    elf = w/'masaustu.elf'
    derle(derleyici, Path('test/kullanici/masaustu.kem'), elf, arm=True)
    if ad == 'ekran':
        return ekran(w, img, elf)
    if ad == 'giris':
        return giris(w, img, elf)
    veri = {'bin': {elf.name: elf.read_bytes()}, 'ayarlar': {'sistem.cfg': b'ekran=1280x800\n'}}
    if ad == 'dosya':
        veri['is'] = {'asli.bin': KAYNAK, 'dolu.bin': b'dokunma', 'not.txt': ('eski eski '+TR).encode()}
        veri['foto'] = {'a.png': PNG[1], 'b.jpeg': jpeg()[0], 'c.png': BOZUK[1]}
        veri['bin'] = veri.pop('bin')
    if ad == 'terminal':
        shutil.copyfile('tests/drivers/ekran/dalga36_terminal_konuk.kem.in', w/'tarih.kem')
        veri[''] = {}
        for kaynak, hedef in [(w/'tarih.kem', 'tarih.elf'), (Path('tests/qemu/uygulama/masa170.kem'), 'yuk.elf')]:
            derle(derleyici, kaynak, w/hedef, arm=True)
            veri[''][hedef] = (w/hedef).read_bytes()
    disk = disk_kur(w, veri, yonetici=True)
    with kabuk_ac(w/'vm', img, True, disk=disk, ek=(*EK, '-no-reboot')) as (s, q, _):
        c = Tablet(w, s, q, img)
        yonetici_giris(s)
        hucre(c, *gorunum139.baslik(), 'Terminal 1', arka=ODAK)
        c.hazir()
        if ad == 'pencere':
            # Klavye tek başına yeniden boyutlandırma ve döşeme yollarını
            # ısıtmıyor. C257-001: aynı tablet ve kısayol dizisini de gönder.
            pencere_girdileri(c, tikla=Tablet.tikla, surukle=Tablet.surukle)
            from time import monotonic
            son = monotonic()+sure
            isindir(c, 0)
            bos = c.bos()
            while monotonic() < son:
                isindir(c, 10)
                assert c.bos() == bos
                sleep(min(10, max(0, son-monotonic())))
            pencere(c, tikla=Tablet.tikla, surukle=Tablet.surukle)
        elif ad == 'dosya':
            dosyalar(c)
            duzenle(c)
            resim(c)
        else:
            terminal(c, surukle=Tablet.surukle, mimari='ARM64')
        c.vurus('esc')
        s.bekle(ISTEM)
        s.komut('sonuc', b'0\n')
        assert c.bos() == 3584
    if ad == 'dosya':
        dogrula(veri_fat(disk))
    print('EL0', ad, 'OK')


if __name__ == '__main__':
    for ad in sys.argv[2:] or ('giris', 'pencere', 'terminal', 'ekran', 'dosya'):
        with TemporaryDirectory(dir='build', prefix='o104-') as tmp:
            kos(Path(tmp).resolve(), sys.argv[1], ad, Path('build/kem_os.img').resolve())
