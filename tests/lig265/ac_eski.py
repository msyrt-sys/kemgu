"""İç döngü açma adayının eski 15 programdaki ARM64 komut maliyeti."""
from pathlib import Path
import sys
import tempfile

from ek import ac

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'lig211'))
from lig import SONUC, kos, oku, ornek, sayac, uret, yaz


def dene(d):
    kos('clang', '-O2', 'tools/hiz/sayac.c', '-o', d / 'saat')
    print('iş', 'boy', 'K', 'U2', 'U4', sep='\t')
    for ad, boylar in SONUC.items():
        ll, = uret(d, ad, 'K')
        ir = oku(ll)
        n = max(boylar)
        satir = [ad, n]
        for k in ('K', 'U2', 'U4'):
            yol = d / (k + '.ll')
            yaz(yol, ir if k == 'K' else ac(ir, int(k[1])))
            blok = sayac(d, ad, k, [yol])
            say = ornek(d, ad, k, n, True)
            satir.append(sum(a*len(b) for a, b in zip(say, blok, strict=True)))
        print(*satir, sep='\t', flush=True)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory(dir='build', prefix='ac265-') as td:
        dene(Path(td))
