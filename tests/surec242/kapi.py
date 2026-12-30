"""Komut tavanları pencere toplamına uygulanır. Kesme payı dahildir."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from time import monotonic

from olc242 import ADET, dene
from imaj197 import bagla
from kabuk import kos

TAVAN = {
    'arm64': dict(surec=1850000, buyuk=2200000, cagri=360000, boru=380000),
    'x86_64': dict(surec=440000, buyuk=800000, cagri=135000, boru=380000),
}


def denetle(m, v):
    assert list(v) == list(ADET) == list(TAVAN[m])
    for ad, tavan in TAVAN[m].items():
        n = sum(v[ad].values())
        assert 0 < v[ad]['kullanici'] < n < tavan, (m, ad, n, tavan)


def kapi(m):
    with TemporaryDirectory(dir='build', prefix='s242-') as td:
        w = Path(td).resolve()
        pc = w/'pc'
        if m == 'x86_64':
            bagla(pc)
        bas = monotonic()
        v = dene(w, m == 'arm64', pc)
        denetle(m, v)
        for ad, tavan in TAVAN[m].items():
            for bozuk in ({'kullanici': 1}, {'kullanici': 0, 'k': 2}, {'kullanici': 1, 'k': tavan-1}):
                try:
                    denetle(m, dict(v, **{ad: bozuk}))
                except AssertionError:
                    continue
                raise AssertionError((ad, bozuk))
        if m == 'x86_64':
            d = w/'kabuk'
            d.mkdir()
            ham = kos(d, pc, 10000, False)
            print('KABUK242 OK 10000 dizi', len(ham), 'bayt')
        print('SUREC242 OK', m, {k: sum(t.values()) for k, t in v.items()},
              '12 sayaç bozması', round(monotonic()-bas, 2), 'sn')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    kapi(sys.argv[1])
