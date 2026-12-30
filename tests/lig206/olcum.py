"""Aynı yerel derleyici ve aynı girdiler, yalnız kitaplık sürümü değişir."""
from pathlib import Path
import os
import sys
import tempfile

KOK = Path(__file__).resolve().parent
sys.path.insert(0, str(KOK.parent / 'lig202'))
import olc
from olc import lig

lig.TABAN = '522b410ae9a18f978e6f37015c48f206d808d707'


def sabitle():
    lig.sinirla()
    if hasattr(os, 'sched_getaffinity'):
        os.sched_setaffinity(0, {max(os.sched_getaffinity(0))})
        print('CPU', os.sched_getaffinity(0), 'yük', os.getloadavg(), flush=True)


if __name__ == '__main__':
    sabitle()
    with tempfile.TemporaryDirectory(dir='build', prefix='olc206-') as td:
        for ad, n, c, y, e, _ in olc.olc(Path(td), sys.argv[1], tekrar=5):
            print(ad,n,c,e,y,round(100*c/y,2),round(e/y,3),flush=True)
