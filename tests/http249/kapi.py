"""Ölçüm ve eşlik için tek dakikalık kapı."""
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic

from boz249 import denetle as boz
from eslik import denetle as eslik
from olc249 import kos

# Toplam komut, kullanıcı komutu, kullanıcı memcpy girişi (istek başına).
# Kesme ve zamanlayıcı gürültüsü için toplamda geniş pay bırak.
TAVAN = {'sayfa': (800000, 72000, 95), 'dosya': (18000000, 3400000, 1150),
         'ardisik': (350000, 60000, 95), 'istemci32': (100000, 28000, 24)}


def uygun(v):
    return (v.keys() == TAVAN.keys() and
            all(len(v[k]) == 3 and v[k][0] >= v[k][1] and
                all(0 < a <= b for a, b in zip(v[k], t)) for k, t in TAVAN.items()))


def sinir(v):
    assert uygun(v), v
    for k, t in TAVAN.items():
        assert not uygun({a: b for a, b in v.items() if a != k})
        for i, en in enumerate(t):
            for n in (0, en+1):
                a = list(v[k])
                a[i] = n
                assert not uygun({**v, k: a})
    print('HTTP249 sayaçlar', v, '28 bozma')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler kapalı')
    bas = monotonic()
    with TemporaryDirectory(dir='build', prefix='k249-') as td:
        boz(Path(td))
        eslik(Path(td))
    sinir(kos())
    sure = monotonic()-bas
    assert sure <= 240, sure  # yalnız takılma sınırı, yük altında 73 sn ölçüldü
    print('HTTP249 OK', round(sure, 2), 'sn')
