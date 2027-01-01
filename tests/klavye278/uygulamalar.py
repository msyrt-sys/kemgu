"""Menü dosyasının kabul ettiği tüm pencere türlerine klavyeyle geç."""
from pathlib import Path
from tempfile import TemporaryDirectory

from klavye import KAYNAK, baslik, kayit, kesit, kos, pikseller, r

# İkinci pencerenin sol üst köşesi ve genişliği. Ortak ızgarada
# gorunum139.pencere, diğerlerinde uygulamaların ilk boyutları.
ORTAK = r.pencere(1280, 800, 2)[1:4]
MENU = {
    'terminal': ORTAK, 'dosyalar': ORTAK, 'duzenle': ORTAK,
    'goruntuleyici': ORTAK, 'ayarlar': ORTAK, 'izleyici': ORTAK,
    'hesapla': (80, 72, 272), 'tarayici': (80, 72, 560),
    'okuyucu': (80, 72, 560), 'galeri': (80, 72, 560),
    'arama': (80, 72, 560), 'saat': (1280-464, 800-24-248, 456),
    'muzik': (80, 72, 400), 'yardim': (80, 72, 640), 'gunluk': (80, 72, 640),
}


def tumu(c):
    v = c.vurus
    for i, (ad, (x, y, gen)) in enumerate(MENU.items()):
        v('f1', 'alt')
        if i:
            v('down')
        v('ret')
        v('spc', 'alt')
        sol = x+gen-2*(22+4)
        pikseller(c, ad, (sol, y+3, r.BEYAZ), (sol+26, y+3, r.KAPAT))
        if ad in ('okuyucu', 'tarayici'):
            v('right', 'alt')
            sol += 8
            pikseller(c, ad+' taşı', (sol, y+3, r.BEYAZ), (sol+26, y+3, r.KAPAT))
        v('tab')
        pikseller(c, ad+' kapat', (sol, y+3, r.ARAC), (sol+26, y+3, r.BEYAZ))
        v('ret')
        c.hazir()
        baslik(c)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    with TemporaryDirectory(dir='build', prefix='u278-') as td:
        fat = kos(Path(td).resolve(), KAYNAK, [tumu, kesit], menu='\n'.join(MENU).encode())
        kayit(fat)
