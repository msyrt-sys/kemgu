"""On beş uygulamada üç boy. Özdeş ARM64 gövdelerinde zamanlama gürültüsünü ele."""
from pathlib import Path
import argparse
import sys
import tempfile
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'lig211'))
from lig import SONUC, kos, ornek, sayac, sinirla, uret


def say(d, ad, derleyici, kip, taban=None):
    ll = uret(d, ad, 'K', derleyici)
    blok = sayac(d, ad, kip, ll)
    if taban and (d/(ad+"T.s")).read_bytes() == (d/(ad+"K.s")).read_bytes():
        return taban
    return [sum(len(b)*n for b, n in zip(blok, ornek(d, ad, kip, boy, True), strict=True))
            for boy in SONUC[ad]]


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('taban')
    p.add_argument('yeni')
    a = p.parse_args()
    sinirla()
    with tempfile.TemporaryDirectory(dir='build', prefix='eski225-') as td:
        d = Path(td)
        kos('clang', '-O2', 'tools/hiz/sayac.c', '-o', d/'saat')
        print('iş\tboy\ttaban_komut\tyeni_komut')
        for ad, boylar in SONUC.items():
            t = say(d, ad, a.taban, 'T')
            k = say(d, ad, a.yeni, 'K', t)
            for boy, once, sonra in zip(boylar, t, k, strict=True):
                print(ad, boy, once, sonra, sep='\t', flush=True)
