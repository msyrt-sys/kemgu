"""Aynı ELF ve vCPU'da sırası dönüşen KVM/Linux turları. Süreler ns/iş."""
import argparse
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory

from olc200 import IS, MASA, arm_olc, denetle, elfler, kaynak, linux, oku


def kiyas(w, imajlar, tur, cpu):
    elf = elfler(w, True, kaynak(True, oku(MASA)))
    sonuc = [[] for _ in range(len(imajlar)+1)]
    for i in range(tur):
        sira = list(range(len(sonuc)))
        if i % 2:
            sira.reverse()
        for j in sira:
            if j == len(imajlar):
                v, t, _ = linux(w, cpu)
            else:
                v, t, _ = arm_olc(w/f'q{i}-{j}', elf, cpu, imajlar[j])
            denetle(v)
            r = {k: t[k]/n for k, n in IS.items()}
            r['gecis'] = r['boru']/2
            sonuc[j].append(r)
            print('tur', i, j, r, flush=True)
    print('iş', *imajlar, 'Linux', 'son/Linux', sep='\t')
    for ad in (*IS, 'gecis'):
        ns = [median(x[ad] for x in grup) for grup in sonuc]
        print(ad, *(f'{x:.3f}' for x in [*ns, ns[-2]/ns[-1]]), sep='\t')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('imaj', type=Path, nargs='+')
    p.add_argument('--tur', type=int, default=11)
    p.add_argument('--cpu', type=int, default=12)
    args = p.parse_args()
    if not __debug__ or args.tur < 1:
        p.error('Denetimler ve en az bir tur gerekli')
    with TemporaryDirectory(dir='build', prefix='k203-') as td:
        kiyas(Path(td).resolve(), args.imaj, args.tur, args.cpu)
