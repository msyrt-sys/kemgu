"""Kayıtlı K.ll ile ek havuzda eşik aşan ayarları tekrar ölç."""
from pathlib import Path
import re
from statistics import median
import sys
import tempfile

from ek import ac

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'lig217'))
from lig import bagla, calistir, cevir, hazirla, oku, yaz

ISLER = 'seyrek sudoku kara fft fark lcs olay bfs canta satranc karar carp'.split()


def kucult(m):
    if re.search(r'call \w+ @' + m[1] + r'\(', m[0]):
        return m[0].replace(') {', ') optsize {', 1)
    return m[0]


def dene(d, ll):
    ir = oku(ll)
    rec = re.sub(r'^define \w+ @(\w+)\(.*?^}', kucult, ir, flags=re.M | re.S)
    hazirla(d, isler=ISLER)
    exe = {}
    for k, s in [('K', ir), ('R', rec), ('U', ac(ir, 4)), ('D', ac(ir, 2))]:
        f = d / (k + '.ll')
        yaz(f, s)
        asm = cevir(d, k, f)
        exe[k] = bagla(d, k, asm)
        print(k, asm.stat().st_size, file=sys.stderr)
    print('iş', 'boy', 'kol', 'K_ns', 'deney_ns', 'en_az', 'ortanca', 'en_çok', sep='\t')
    for ad in ISLER:
        for b in range(3):
            for k in ('RUD' if ad in ('sudoku', 'kara') else 'UD'):
                a, y = [], []
                for t in range(9):
                    sira = ['K', k] if t % 2 else [k, 'K']
                    o = {s: calistir(exe[s], ad, b, 81) for s in sira}
                    if o['K'][:2] != o[k][:2]:
                        raise ValueError(ad)
                    a.append(o['K'][2])
                    y.append(o[k][2])
                r = [x/z for x, z in zip(a, y)]
                print(ad, b, k, min(a), min(y), *(f'{v:.4f}' for v in (min(r), median(r), max(r))),
                      sep='\t', flush=True)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory(dir='build', prefix='tekrar265-') as td:
        dene(Path(td), Path(sys.argv[1]))
