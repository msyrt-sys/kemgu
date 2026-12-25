"""İlk masaüstü karesini üret veya yerel seri kaydını çevrimdışı denetle."""
import argparse
from pathlib import Path
import re
import sys

KOK = Path(__file__).resolve().parents[2]
if __name__ == '__main__':
    sys.path[:0] = [str(KOK/d) for d in ('tests/qemu', 'tests/drivers/uart',
                                         'tests/drivers/disk', 'tests/drivers/ag', 'tools/codex')]

from masa_piksel import ILK, model
from masa_ozet import ozetler

KIPLER = ((1024, 768), (1366, 768), (1920, 1080))
# Saat, ağ, pil ve bellek sayaçları değişir. Çubukta yalnız ilk 80 piksel.
DISARIDA = ('saat', 'ağ', 'pil', 'bellek')


def beklenen(g, y):
    if (g, y) not in KIPLER:
        raise ValueError(f'Kapsam dışı GOP kipi {g}x{y}')
    return ozetler(model(g, y), g, y, ILK)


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
