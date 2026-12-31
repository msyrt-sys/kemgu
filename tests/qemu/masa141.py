"""Kurulu masaüstünde girişten dosya içeriklerine kadar kullanıcı yolları."""
import gorunum139
from pathlib import Path
from tempfile import TemporaryDirectory

from ekran135 import KAYNAK, bellek_bekle, m
from oturum104 import kayit

VERI = b'\0ilk\xffson\n'


def dugme(c, x, metin):
    m.hucre(c, x, 136, metin, on=gorunum139.BEYAZ, arka=gorunum139.ARAC)


def dosyalar(c):
    m.menu(c, 1, 0, False)
    m.ac(c, 'IS/', True)
    m.sec(c, 'asli.bin')
    c.vurus('c', 'ctrl')
    m.hucre(c, *gorunum139.durum(), 'Dosya panoda', arka=m.ALT)
    c.vurus('backspace')
    m.ac(c, 'HEDEF/', True)
    c.vurus('v', 'ctrl')
    m.hucre(c, *gorunum139.durum(), 'İşlem tamamlandı', arka=m.ALT)
    m.sec(c, 'asli.bin')
    c.tikla(252, 141)
    m.hucre(c, *gorunum139.durum(), 'Dosya panoda', arka=m.ALT)
    c.tikla(332, 141)
    m.hucre(c, *gorunum139.kutu(1280, 800), 'Hedef zaten var', arka=gorunum139.HATA, on=gorunum139.HATA_ON)
    c.vurus('esc')
    c.vurus('f4', 'alt')
    m.odak(c, 1)
    print('Dosya panosu ve çakışma OK', flush=True)


def kaydet(c):
    m.menu(c, 2, 1, False)
    dugme(c, 128, 'Kaydet')
    c.vurus('a')
    c.vurus('f1', 'alt', 'shift')
    c.vurus('up')
    c.vurus('ret')
    m.hucre(c, *gorunum139.kutu(1280, 800), 'Bilgisayar kapatılsın mı? E/H', arka=gorunum139.BOLME, on=gorunum139.BEYAZ)
    m.hucre(c, *gorunum139.kutu(1280, 800, aciklama=True), 'Kayıtsız belgeler silinecek.', arka=gorunum139.BOLME, on=gorunum139.BEYAZ)
    c.tikla(530, 410)
    # İptal tıklaması işlensin. Kapanış sorusu varken Ctrl+S yok sayılır.
    m.hucre(c, *gorunum139.kutu(1280, 800), ' '*28)
    c.hazir()
    c.vurus('s', 'ctrl')
    dugme(c, 824, 'Klasör')
    c.vurus('f4')
    dugme(c, 128, 'Seç')
    c.vurus('esc')
    dugme(c, 824, 'Klasör')
    c.tikla(856, 141)
    m.ac(c, 'IS/', True)
    c.tikla(134, 141)
    dugme(c, 824, 'Klasör')
    c.input('not.txt')
    m.hucre(c, *gorunum139.durum(), 'Kaydedildi', arka=m.ALT)
    c.vurus('f4', 'alt')
    m.odak(c, 1)
    print('Kirli belge ve klasör seçimi OK', flush=True)


def ayarlar(c):
    m.menu(c, 4, 2, False)
    dugme(c, 128, 'Ağ')
    c.vurus('f1')
    m.hucre(c, *gorunum139.hucre(2), 'Genel  |  Ağ  ·  Kablolu; Wi-Fi yok', arka=m.ODAK)
    c.tikla(142, 141)
    dugme(c, 128, 'Ağ')
    c.vurus('up')
    c.vurus('down')
    m.hucre(c, *gorunum139.ayar(2, 16), 'Tarih ve saat', on=gorunum139.BEYAZ, arka=gorunum139.SECIM)
    c.vurus('ret')
    c.input('202502290915')
    m.hucre(c, *gorunum139.durum(), 'Geçersiz tarih veya saat', arka=m.ALT)
    c.tikla(170, 582)
    c.input('202802291430')
    m.hucre(c, *gorunum139.durum(), 'Oturum saati ayarlandı', arka=m.ALT)
    m.hucre(c, 1208, 784, '14:30:', arka=m.ALT)
    c.vurus('f4', 'alt')
    m.odak(c, 1)
    print('Kablolu ağ, geçersiz gün ve artık yıl OK', flush=True)
    c.vurus('l', 'ctrl', 'alt')
    m.hucre(c, 32, 112, 'TR-Q  Büyük harf kapalı', arka=gorunum139.PASIF)
    m.hucre(c, 32, 128, 'Parolanı unuttuysan yöneticine başvur', arka=gorunum139.PASIF)
    c.vurus('caps_lock')
    m.hucre(c, 32, 112, 'TR-Q  Büyük harf açık', arka=gorunum139.PASIF)
    c.vurus('caps_lock')
    c.input('deneme43')
    m.odak(c, 1)
    print('Kilit, büyük harf ve parola OK', flush=True)


def yetkisiz(w, img, elf):
    # Aynı ayar dosyasını okuyan normal hesap güç satırından başa dönmeli.
    w.mkdir()
    veri = {'bin': {elf.name: elf.read_bytes()}, 'ayarlar': {'sistem.cfg': b'ekran=1280x800\n'},
            'sistem': {'kullanicilar': kayit('ada', 1000, 42, 'deneme43')}}
    disk = m.disk_kur(w, veri)
    bellek_bekle()
    with m.kabuk_ac(w/'vm', img, True, disk=disk, ek=(*m.EK, '-no-reboot')) as (s, q, _):
        s.yaz(b'giris ada\n')
        s.bekle(b'PAROLA\n')
        s.yaz(b'deneme43\n')
        c = m.Tablet(w, s, q, img)
        m.odak(c, 1)
        m.menu(c, 4, 0, False)
        c.vurus('up')
        m.hucre(c, *gorunum139.ayar(2, 15), 'Güç düğmesi', on=gorunum139.BEYAZ, arka=gorunum139.SECIM)
        c.vurus('down')
        m.hucre(c, *gorunum139.ayar(2, 0), 'Yazı', on=gorunum139.BEYAZ, arka=gorunum139.SECIM)
        c.vurus('esc')
        s.bekle(m.ISTEM)
        s.komut('sonuc', b'0\n')
    print('Normal kullanıcıda tarih satırı atlandı')


def main():
    bellek_bekle()
    with TemporaryDirectory(dir='build', prefix='m141-') as td:
        w = Path(td).resolve()
        elf = w/'masaustu.elf'
        m.derle('build/codegen', KAYNAK, elf, arm=True)
        veri = {'bin': {elf.name: elf.read_bytes()}, 'is': {'asli.bin': VERI}, 'hedef': {},
                'ayarlar': {'sistem.cfg': b'ekran=1280x800\n'}}
        disk = m.disk_kur(w, veri, yonetici=True)
        img = Path('build/kem_os.img').resolve()
        bellek_bekle()
        with m.kabuk_ac(w/'arm', img, True, disk=disk, ek=(*m.EK, '-no-reboot')) as (s, q, _):
            c = m.Tablet(w, s, q, img)
            m.yonetici_giris(s)
            m.odak(c, 1)
            dosyalar(c)
            kaydet(c)
            ayarlar(c)
            c.vurus('esc')
            s.bekle(m.ISTEM)
            s.komut('sonuc', b'0\n')
        fat = m.veri_fat(disk)
        fat.verify_info()
        assert fat.get('/IS/not.txt') == b'a'
        assert fat.get('/IS/asli.bin') == fat.get('/HEDEF/asli.bin') == VERI
        print('Kaynak, hedef ve belge baytları OK')
        yetkisiz(w/'normal', img, elf)


if __name__ == '__main__':
    main()
