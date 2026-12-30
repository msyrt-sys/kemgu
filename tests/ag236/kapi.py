"""Üretim çekirdeği, QMP yuvaları, iki aygıt ve olumsuz örnekler."""
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic

from olc236 import aktar
from imaj197 import bagla
from coklu import olc
from boz236 import denetle

# 512 KiB/yön ve sekiz bağlantı. Ara sonuçlar ve paylar bulgu belgesinde.
TAVAN = dict(al=4.45, yaz=6.7, tur=8000, kisa=45000)


def uygun(v, akis):
    return (v.keys() == TAVAN.keys() and all(0 < v[k] <= t for k, t in TAVAN.items())
            and akis.keys() == {1, 8, 32} and all(0 < x <= 8000 for x in akis.values())
            and max(akis.values()) <= 1.08*min(akis.values()))


def sinir(v, akis):
    assert uygun(v, akis), (v, akis)
    for k, t in TAVAN.items():
        for n in (0, t+1):
            assert not uygun({**v, k: n}, akis)
    for k in akis:
        assert not uygun(v, {**akis, k: 0})
    assert not uygun(v, dict.fromkeys(akis, 8001))
    assert not uygun(v, {1: 5000, 8: 5000, 32: 5500})
    assert not uygun({}, akis) and not uygun(v, {})
    print('AG236 sayaçlar', v, akis, '15 bozma')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler kapalı')
    bas = monotonic()
    with TemporaryDirectory(dir='build', prefix='k236-') as td:
        w = Path(td).resolve()
        denetle(w)
        pc = w/'pc'
        bagla(pc)
        sinir(aktar(pc, True), olc(w, pc))
    sure = monotonic()-bas
    assert sure <= 60, sure
    print('AG236 OK', round(sure, 2), 'sn')
