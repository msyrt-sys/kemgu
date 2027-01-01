"""Kökten, sinirli.sh ile. Eski ve yeni derleyici aynı girdiyi okur."""
from pathlib import Path
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'lig217'))
from lig import ISLER, hazirla, kaynak, kos, yaz
from olc import tablo


def olc(eski, yeni, isler):
    d = Path(tempfile.mkdtemp(dir='build', prefix='olc265-'))
    hazirla(d, isler=isler)
    f = d / 'lig.kem'
    yaz(f, kaynak())
    kollar = {}
    for ad, ikili in [('K', yeni), ('T', eski)]:
        kos(ikili, '--check', f)
        kollar[ad] = d / (ad + '.ll')
        yaz(kollar[ad], kos(ikili, '--llvm', f))
    kollar['C'] = None
    tablo(d, kollar, isler, tur=81)


if __name__ == '__main__':
    olc(sys.argv[1], sys.argv[2], sys.argv[3:] or ISLER)
