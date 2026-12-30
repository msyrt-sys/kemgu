"""Kısa kapı dışında kabul, ret ve tanı eşliği. IR'ı değişenlerde hedef ayrımı."""
from collections import Counter
from pathlib import Path
import subprocess as sp
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'kusur256'))
from eslik import kos


def hedef(ikililer, yol):
    for mimari in ('arm64', 'x86_64-none', 'x86_64'):
        a, b = [sp.run([f, '--llvm', '--mimari', mimari, yol], capture_output=True,
                       timeout=120) for f in ikililer]
        if a.returncode not in (0, 1) or (a.returncode, a.stdout, a.stderr) != (
                b.returncode, b.stdout, b.stderr):
            raise ValueError((mimari, yol))


def karsilastir(ikililer):
    if Path(ikililer[0]).samefile(ikililer[1]):
        raise ValueError('İki farklı ikili gerekli')
    yollar = sp.check_output(['git', 'ls-files', '-z', '--', '*.kem']).decode().split('\0')[:-1]
    say = Counter()
    for yol in yollar:
        a, b = [kos(f, '--check', yol) for f in ikililer]
        if a != b:
            raise ValueError(('Tanı', yol))
        say['ret' if a[0] else 'kabul'] += 1
        if a[0]:
            continue
        x, y = [kos(f, '--llvm', yol) for f in ikililer]
        if x[0] != y[0] or x[2] != y[2]:
            raise ValueError(('LLVM', yol))
        if x[0]:
            say['üretim reddi'] += 1
        elif x == y:
            say['aynı IR'] += 1
        else:
            sp.run(['opt', '-passes=verify', '-disable-output', '-'], input=y[1],
                   timeout=60, check=True)
            hedef(ikililer, yol)
            print('Konak IR farkı', yol, flush=True)
            say['farklı IR'] += 1
    if not min(say['kabul'], say['ret'], say['aynı IR']):
        raise ValueError('Eksik tarama')
    print('EŞLİK', len(yollar), dict(say))


if __name__ == '__main__':
    karsilastir(sys.argv[1:])
