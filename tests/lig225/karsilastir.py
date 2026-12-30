"""Taban ve yeni üretici aynı girdide. sinirli.sh içinde, kökten çalıştırılır."""
import argparse
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'lig217'))
from lig import ISLER, hazirla, kaynak, kos, yaz
from olc import tablo


def olc():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('taban', type=Path)
    p.add_argument('yeni', type=Path)
    p.add_argument('--tur', type=int, default=41)
    p.add_argument('--isler', nargs='+', choices=ISLER, default=ISLER)
    p.add_argument('--boy', nargs='+', type=int, choices=range(3), default=[2])
    a = p.parse_args()
    d = Path(tempfile.mkdtemp(dir='build', prefix='olc225-'))
    hazirla(d, a.boy, a.isler)
    f = d / 'lig.kem'
    yaz(f, kaynak())
    kollar = {}
    for ad, derleyici in [('T', a.taban), ('K', a.yeni)]:
        kos(derleyici, '--check', f)
        kollar[ad] = d / (ad + '.ll')
        yaz(kollar[ad], kos(derleyici, '--llvm', f))
    kollar['C'] = None
    tablo(d, kollar, a.isler, a.boy, a.tur)


if __name__ == '__main__':
    olc()
