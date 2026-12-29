"""İlk masaüstü karesini üret veya yerel seri kaydını çevrimdışı denetle."""
import argparse
from pathlib import Path
import re
import sys

KOK = Path(__file__).resolve().parents[2]
if __name__ == '__main__':
    sys.path[:0] = [str(KOK/d) for d in ('tests/qemu', 'tests/drivers/uart',
                                         'tests/drivers/disk', 'tests/drivers/ag', 'tools/codex', 'tools')]

from kosucu.masa120 import ciz
from masa_ozet import ozetler

KIPLER = ((1024, 768), (1366, 768), (1920, 1080))
# Saat, ağ, pil ve bellek sayaçları değişir. Çubukta yalnız ilk 80 piksel.
DISARIDA = ('saat', 'ağ', 'pil', 'bellek')


def ilk(g):
    # Seri özet alanı mantıksal pencere başlangıcını kullanıyor.
    return (1, 96, 0 if g == 1920 else 64)


class Tuval:
    """RGB kare. CI konağında Pillow yok, bu denetim yalnız standart kütüphaneyi kullanır."""
    def __init__(self, g, y, renk):
        self.g, self.y, self.v = g, y, bytearray(renk.to_bytes(3, 'big')*(g*y))

    def dolu(self, renk, sol, ust, sag, alt):
        satir = renk.to_bytes(3, 'big')*(min(sag, self.g)-sol)
        for r in range(ust, min(alt, self.y)):
            self.v[3*(r*self.g+sol):3*(r*self.g+sol)+len(satir)] = satir

    def koy(self, sol, ust, gen, veri):
        for r in range(len(veri)//(3*gen)):
            i = 3*((ust+r)*self.g+sol)
            self.v[i:i+3*gen] = veri[3*gen*r:3*gen*(r+1)]

    def iki_kat(self):
        cikti = bytearray()
        for r in range(self.y):
            s = self.v[3*self.g*r:3*self.g*(r+1)]
            cikti += b''.join(s[i:i+3]*2 for i in range(0, len(s), 3))*2
        return bytes(cikti)


def model(g, y):
    """Yalnız dört özet alanını bağımsız PSF ve renklerle kur."""
    _, x, ust = ilk(g)
    buyuk = g == 1920
    if buyuk:
        g, y = g//2, y//2
    im = Tuval(g, y, 0x101e30)
    # Ölçekli görüntüde son tam hücrenin altı boş bırakılır.
    if buyuk:
        y = y//16*16

    def yaz(x, ust, metin, arka, on=0xe6eef5):
        im.koy(x, ust, 8*len(metin), ciz(metin, arka, on))

    for r in range(64):
        im.dolu((16 << 16) + (30+r//24)*256 + 48+r//24, 0, r, g, r+1)
    im.dolu(0x223249, 0, y-24, 80, y)
    im.dolu(0x72839a, 0, y-24, 80, y-23)
    im.dolu(0x2563eb, 8, y-20, 68, y)
    yaz(8, (y-16)//16*16, ' KEMGU', 0x2563eb, 0xffffff)

    if buyuk:
        # Seri içerik bölgesi simgenin sağ üst köşesini de kapsar.
        im.dolu(0x326fb2, 48, 16, 60, 28)
        im.dolu(0x17283b, 48, 17, 59, 28)
    im.dolu(0x72839a, x, ust, x+160, ust+56)
    im.dolu(0x2a6099, x+1, ust+1, x+160, ust+28)
    yaz(x+8, ust+8, 'Terminal 1', 0x2a6099)
    im.dolu(0x17283b, x+1, ust+28, x+160, ust+56)
    for sol, ad, kisayol in ((x+8, 'Kopyala', 'Ctrl+C'), (x+142, 'Yapıştır', 'Ctrl+V')):
        sag = sol+24+8*(len(ad)+len(kisayol))
        im.dolu(0x829ab5, sol, ust+36, sag, ust+60)
        im.dolu(0x223042, sol+1, ust+37, sag-1, ust+59)
        yaz(sol+8, ust+40, ad, 0x223042, 0xffffff)
        yaz(sol+16+8*len(ad), ust+40, kisayol, 0x223042, 0xb1cce8)
    return im.iki_kat() if buyuk else bytes(im.v)


def beklenen(g, y):
    if (g, y) not in KIPLER:
        raise ValueError(f'Kapsam dışı GOP kipi {g}x{y}')
    return ozetler(model(g, y), g, y, ilk(g))


def denetle(veri):
    if not veri.endswith(b'\n'):
        raise ValueError('Yarım seri satırı')
    satirlar = [s for s in veri.splitlines() if s.startswith((b'MASAUSTU HAZIR', b'EKRAN OZET'))]
    hazir = re.fullmatch(rb'MASAUSTU HAZIR (\d+)x(\d+)', satirlar[0]) if satirlar else None
    if not hazir or len(satirlar) != 5:
        raise ValueError('Tek hazır satırı ve dört sıralı bölge bekleniyor')
    boy = tuple(map(int, hazir.groups()))
    for hedef, gelen in zip(beklenen(*boy), satirlar[1:]):
        if hedef != gelen:
            raise ValueError(f'Bölge uyuşmadı {hedef!r} / {gelen!r}')
    return boy


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    grup = p.add_mutually_exclusive_group(required=True)
    grup.add_argument('--gunluk', type=Path)
    grup.add_argument('--uret', action='store_true')
    a = p.parse_args()
    if a.uret:
        for g, y in KIPLER:
            print(f'MASAUSTU HAZIR {g}x{y}')
            for s in beklenen(g, y):
                print(s.decode('ascii'))
    else:
        try:
            print('H6 GOP OK', denetle(a.gunluk.read_bytes()))
        except (OSError, ValueError) as e:
            p.error(str(e))
