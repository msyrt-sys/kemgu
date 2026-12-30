"""Aynı kaynağı iki derleyiciyle ölç, sıra her turda değişsin."""
import sys
import tempfile
from pathlib import Path
from statistics import median
from lig import KOK, SONUC, bagla, kos, sinirla, uret, CPU


def karsilastir(d, eski, yeni, ad, n, dogru):
    kem = KOK/((ad if ad in SONUC else 'dongu/'+ad)+'.kem.in')
    cift = []
    for i, yol in enumerate((eski, yeni)):
        adim = ad+str(i)
        ll = uret(d, adim, 'K', yol, kem)
        cift.append(bagla(d/adim, ll, 'K'))
    import subprocess as sp
    veri = [[], []]
    for tur in range(16):
        for i in (tur%2, 1-tur%2):
            p = sp.run(['taskset', '-c', str(CPU), d/'saat', cift[i], str(n)],
                       capture_output=True, encoding='utf-8', check=True, timeout=30)
            if p.stdout != dogru:
                raise ValueError((ad, i, p.stdout, dogru))
            u, s, _ = map(int, p.stderr.split())
            if tur:
                veri[i].append(u+s)
    a, b = map(median, veri)
    print(ad, n, a, b, round(a/b, 4), flush=True)


if __name__ == '__main__':
    sinirla()
    with tempfile.TemporaryDirectory(dir='build', prefix='deney211-') as td:
        d = Path(td)
        kos('clang', '-O2', 'tools/hiz/sayac.c', '-o', d/'saat')
        for ad in sys.argv[3:]:
            if ad in SONUC:
                n = max(SONUC[ad])
                dogru = SONUC[ad][n]
            elif ad in ('uclar', 'yarim', 'cift'):
                n = 8192
                t = sum(i+2*(n-1-i) for i in range(n//2))
                if ad == 'cift':
                    t = sum(i+2*(i+1) for i in range(0, n, 2))
                dogru = str(t*4096 + sum(range(4096)))+'\n'
            elif ad == 'halka':
                n = 4096*4096
                dogru = str(n*4095)+'\n'
            elif ad == 'secim':
                n = 7000000
                m = n//7
                toplam = m*(3*8589934592+3-4) + 21*m*(m-1)//2
                dogru = str(toplam)+'\n'
            else:
                raise ValueError(ad)
            karsilastir(d, sys.argv[1], sys.argv[2], ad, n, dogru)
