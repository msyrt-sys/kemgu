"""20 TCG penceresi, iki SMP açılışı ve dört geçici üretim bozması."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic

from olc207 import kos, IS
from imaj197 import bagla
from sira207 import sira, sinama
from boz207 import boz

# Tüm pencere, iki kip toplamı. TCG kesmeleri ve ağ zamanlaması için pay.
TAVAN = dict(bos=130000, yaz=65000, oku=65000, pid=1320000, sayfa=9000,
             surec=18500000, boru=360000, boru_akis=450000, dort=155000,
             altmisdort=850000, ayir=7500, iade=4000, bilesik=1900000,
             yazi=1100000, kaydir=2100000, sabit=1850000, cift=80000,
             tcp=500000, tcp_akis=410000, buyuk=49000000)


def denetle(v):
    assert list(v) == list(TAVAN) == list(IS)
    for ad, (k, u, _) in v.items():
        assert 0 < u and 0 <= k and k+u < TAVAN[ad], (ad, k, u, TAVAN[ad])
        if ad not in ('sayfa', 'ayir', 'iade', 'bilesik', 'yazi', 'kaydir', 'sabit'):
            assert k > 0, ad


def kapi():
    bas = monotonic()
    os.environ['KEMGU_HIZLANDIRICI'] = 'tcg'
    with TemporaryDirectory(dir='build', prefix='k207-') as td:
        w = Path(td).resolve()
        pc = w/'pc'
        bagla(pc)
        v = kos(w, pc)
        denetle(v)
        for ad, t in TAVAN.items():
            for satir in ((0, 0, ''), (t-1, 1, '')):
                try:
                    denetle(dict(v, **{ad: satir}))
                except AssertionError:
                    continue
                raise AssertionError((ad, satir))
        elf = sinama(w)
        for cpu in (2, 4):
            sira(w, pc, elf, cpu)
        boz(w, pc, elf)
    sure = monotonic()-bas
    print('IPC207 OK', len(v), 'pencere, 2/4 vCPU, 4 bozma', round(sure, 2), 'sn')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    kapi()
