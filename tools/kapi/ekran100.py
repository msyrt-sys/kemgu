"""İlk masaüstü karesini üret veya yerel seri kaydını çevrimdışı denetle."""
import argparse
from pathlib import Path
import re
import sys

KOK = Path(__file__).resolve().parents[2]
if __name__ == '__main__':
    sys.path[:0] = [str(KOK/d) for d in ('tests/qemu', 'tests/drivers/uart',
                                         'tests/drivers/disk', 'tests/drivers/ag', 'tools/codex', 'tools')]

from PIL import Image
from kosucu.masa120 import ciz
from masa_ozet import ozetler

KIPLER = ((1024, 768), (1366, 768), (1920, 1080))
# Saat, ağ, pil ve bellek sayaçları değişir. Çubukta yalnız ilk 80 piksel.
DISARIDA = ('saat', 'ağ', 'pil', 'bellek')


def ilk(g):
    # Seri özet alanı mantıksal pencere başlangıcını kullanıyor.
    return (1, 96, 0 if g == 1920 else 64)


def model(g, y):
    """Yalnız dört özet alanını bağımsız PSF ve renklerle kur."""
    _, x, ust = ilk(g)
    boy = (g, y)
    buyuk = g == 1920
    if buyuk:
        g, y = g//2, y//2
    im = Image.new('RGB', (g, y), '#101e30')
    # Ölçekli görüntüde son tam hücrenin altı boş bırakılır.
    if buyuk:
        y = y//16*16

    def yaz(x, ust, metin, arka, on=0xe6eef5):
        im.paste(Image.frombytes('RGB', (8*len(metin), 16), ciz(metin, arka, on)), (x, ust))

    for r in range(64):
        im.paste((16, 30+r//24, 48+r//24), (0, r, g, r+1))
    im.paste('#223249', (0, y-24, 80, y))
    im.paste('#72839a', (0, y-24, 80, y-23))
    im.paste('#2563eb', (8, y-20, 68, y))
    yaz(8, (y-16)//16*16, ' KEMGU', 0x2563eb, 0xffffff)

    if buyuk:
        # Seri içerik bölgesi simgenin sağ üst köşesini de kapsar.
        im.paste('#326fb2', (48, 16, 60, 28))
        im.paste('#17283b', (48, 17, 59, 28))
    im.paste('#72839a', (x, ust, x+160, ust+56))
    im.paste('#2a6099', (x+1, ust+1, x+160, ust+28))
    yaz(x+8, ust+8, 'Terminal 1', 0x2a6099)
    im.paste('#17283b', (x+1, ust+28, x+160, ust+56))
    for sol, ad, kisayol in ((x+8, 'Kopyala', 'Ctrl+C'), (x+142, 'Yapıştır', 'Ctrl+V')):
        sag = sol+24+8*(len(ad)+len(kisayol))
        im.paste('#829ab5', (sol, ust+36, sag, ust+60))
        im.paste('#223042', (sol+1, ust+37, sag-1, ust+59))
        yaz(sol+8, ust+40, ad, 0x223042, 0xffffff)
        yaz(sol+16+8*len(ad), ust+40, kisayol, 0x223042, 0xb1cce8)
    return im.resize(boy, Image.Resampling.NEAREST).tobytes() if buyuk else im.tobytes()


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
