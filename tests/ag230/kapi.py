"""Kısa ARM kapısı. --pc ile ayrıca hazır x86_64 imajında ölç."""
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic

from olc230 import ADET, PC, bol, olc, yuva
from eslik import eslik

# Paket başına toplam konuk komutu. Zamanlayıcı kesmeleri için pay bırak.
TAVAN = {
    True: dict(arp_y=465, arp_a=315, udp_y=2750, udp_a=2700, tcp_y=4900, tcp_a=4150),
    False: dict(arp_y=510, arp_a=340, udp_y=2600, udp_a=2450, tcp_y=4750, tcp_a=4000),
}


def uygun(v, t):
    return v.keys() == t.keys() and all(0 < v[k] <= t[k] for k in t)


def hizli(once, sonra):
    return 0 < sonra < 0.9*once


def denetle(arm):
    t = TAVAN[arm]
    assert list(t) == list(ADET)
    v = olc(arm)
    assert uygun(v, t), (v, t)
    for k in t:
        for n in (0, t[k]+1):
            assert not uygun({**v, k: n}, t), (k, n)
    assert not uygun({}, t)
    y = yuva(arm)
    b = bol(arm)
    for once, sonra in [(y['kopyali'], y['yerinde']), (b['birlesik'], b['ayrik'])]:
        assert hizli(once, sonra), (once, sonra)
        assert not hizli(once, once) and not hizli(once, 0)
    print('AG230', 'arm64' if arm else 'x86_64', len(v), 'pencere,',
          2*len(t)+5, 'sayaç bozması')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    p = argparse.ArgumentParser()
    p.add_argument('--pc', action='store_true')
    a = p.parse_args()
    bas = monotonic()
    with TemporaryDirectory(dir='build', prefix='k230-') as td:
        eslik(Path(td))
    denetle(True)
    if a.pc:
        denetle(False)
        from aktar230 import aktar
        aktar(PC, True)
    print('AG230 OK', round(monotonic()-bas, 2), 'sn')
