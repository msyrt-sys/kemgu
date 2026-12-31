"""Kısa kapı dışında, tohumdan üç ayrı derlenebilir bozma."""
from pathlib import Path
import subprocess as sp
import sys
import tempfile

from denetle import GIZLI, KORPUS, RT, ZAMAN, denetle, izler, kos, yaz


def dene(d, eski, yeni='build/kemgu'):
    kaynak = Path('selfhost/codegen.kem').read_text(encoding='utf-8')
    f = d / 'boz.kem'
    # İki yanlı kırpmayı dz_kirp ya da kirp_dene üretir: ikisi birlikte kapanır.
    for i, izi in enumerate((['eğer dq.sayili ve dq.esit ve dq.artar'],
                             ['eğer kirp_dene(p, idx)', 've dz_kirp(p, a, p.cocuk[cb+i+1])'],
                             ['ve yaprak_gom(p, idx, fname)'])):
        bozuk = kaynak
        for iz in izi:
            if kaynak.count(iz) != 1:
                raise ValueError(iz)
            # Bu işlevler IR yazar: çağrıyı kısa devre ile engelle.
            bag, ifade = iz.split(' ', 1)
            bozuk = bozuk.replace(iz, bag + ' yanlış ve ' + ifade)
        yaz(f, bozuk)
        ll = d / 'boz.ll'
        yaz(ll, kos('build/kurucu', '--llvm', '--tahliye', f))
        exe = d / 'boz'
        kos('clang', '-O0', ll, RT, '-lm', '-o', exe)
        ir = kos(exe, '--llvm', KORPUS)
        sp.run(['opt', '-passes=verify', '-disable-output', '-'], input=ir.encode(),
               timeout=30, check=True)
        if izler(ir) != tuple(i != j for j in range(3)):
            raise ValueError((i, izler(ir)))
        try:
            denetle(ir)
        except ValueError:
            print('KIRMIZI', *izi, izler(ir), flush=True)
        else:
            raise ValueError('Bozma kaçtı')
        exe.unlink()
        ll.unlink()
    for kip, ek in [('arm64', ''), ('x86_64-none', ''), ('gizli', GIZLI), ('zaman', ZAMAN)]:
        yaz(f, KORPUS.read_text(encoding='utf-8') + ek)
        arg = ['--llvm', *([] if ek else ['--mimari', kip]), f]
        a, b = (kos(k, *arg) for k in (eski, yeni))
        if not a.startswith('target triple') or a != b:
            raise ValueError(kip)
        print(kip, len(a.encode()), 'bayt eşit')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory(dir='build', prefix='boz265-') as td:
        dene(Path(td), *sys.argv[1:])
