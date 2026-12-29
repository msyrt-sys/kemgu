"""Sahne kancası olmadan, gerçek tablette dar pencere ve konum belleği."""
import gorunum139
from pathlib import Path
from tempfile import TemporaryDirectory

from ekran135 import KAYNAK, bellek_bekle, m


def dene(c, ad):
    m.odak(c, 1)
    # 32 sütunda son sözcüğün ilk altı harfi önceki satıra sığar.
    c.surukle(895, 599, 367, 279)
    c.input('echo '+'a'*25+' calistir')
    m.hucre(c, *gorunum139.hucre(satir=2), 'a'*25+'       ')
    m.hucre(c, *gorunum139.hucre(satir=3), 'calistir')
    m.menu(c, 1, 0, False)
    m.hucre(c, *gorunum139.baslik(), 'Terminal 1', arka=gorunum139.PASIF)
    m.hucre(c, *gorunum139.baslik(2), 'Dosyalar', arka=m.ODAK)
    m.ac(c, 'IS/', True)
    m.sec(c, ad)
    # 30 sütun, 15 satır. Listede 10 sütun soldaki disklere ayrılmıştır.
    c.surukle(911, 631, 367, 407)
    m.hucre(c, 200, 176, ad[:19]+'…', arka=gorunum139.SECIM, on=gorunum139.BEYAZ)
    m.hucre(c, 120, 384, '1 öğe', arka=m.ALT)
    m.hucre(c, 128, 136, 'Yardım', arka=gorunum139.ARAC, on=gorunum139.BEYAZ)
    c.vurus('f1')
    m.hucre(c, 120, 160, ad, satirlar=13)
    c.vurus('esc')
    m.hucre(c, 200, 176, ad[:19]+'…', arka=gorunum139.SECIM, on=gorunum139.BEYAZ)
    c.vurus('right', 'alt')
    m.hucre(c, 128, 104, 'Dosyalar', arka=m.ODAK)
    c.vurus('f4', 'alt')
    m.odak(c, 1)
    m.menu(c, 1, 1, False)
    m.hucre(c, 128, 104, 'Dosyalar', arka=m.ODAK)
    # Konum korunur, dizin yeniden /ev olur. Aynı tek öğeli dizine gir.
    m.hucre(c, 136, 136, 'Yardım', arka=gorunum139.ARAC, on=gorunum139.BEYAZ)
    y, _ = m.hucre(c, 208, 176, 'IS/', satirlar=6, on=gorunum139.DIZIN)
    for _ in range(1+(y-176)//16):
        c.vurus('down')
    m.hucre(c, 208, y, 'IS/', arka=gorunum139.SECIM, on=gorunum139.BEYAZ)
    c.vurus('ret')
    m.hucre(c, 128, 384, '1 öğe', arka=m.ALT)
    print('Sarma, iki başlık, tam ad, dar alt satır ve yeniden açma OK')


def main():
    bellek_bekle()
    with TemporaryDirectory(dir='build', prefix='kenar135-') as td:
        w = Path(td).resolve()
        m.derle('build/codegen', KAYNAK, w/'masaustu.elf', arm=True)
        ad = 'kıyıda-güneşli-bir-sabah.txt'
        veri = {'bin': {'masaustu.elf': (w/'masaustu.elf').read_bytes()},
                'ayarlar': {'sistem.cfg': b'ekran=1280x800\n'}, 'is': {ad: b'1'}}
        disk = m.disk_kur(w, veri, yonetici=True)
        img = Path('build/kem_os.img').resolve()
        bellek_bekle()
        with m.kabuk_ac(w/'arm', img, True, disk=disk, ek=(*m.EK, '-no-reboot')) as (s, q, _):
            c = m.Tablet(w, s, q, img)
            m.yonetici_giris(s)
            dene(c, ad)
            c.vurus('esc')
            s.bekle(m.ISTEM)
            s.komut('sonuc', b'0\n')


if __name__ == '__main__':
    main()
