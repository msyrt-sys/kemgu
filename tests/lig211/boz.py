"""Kısa kapıdan ayrı, eski tohum ile her üretim kuralını tek başına boz."""
from pathlib import Path
import subprocess as sp
import sys
import tempfile
from kanit import KAYNAK, yapi
from lig import bagla, kos, oku, sinirla, yaz


def dene(d, taban):
    kaynak = oku(Path('selfhost/codegen.kem'))
    for no, (a, b) in enumerate([
        ('ve metin_esit(fad, "değer") ve int_ll_mi(pt)', 've yanlış ve int_ll_mi(pt)'),
        ('indis = q.ara_deger;', 'indis = n;'),
        ('k = maske_kapi(p, son_cocuk(p, idx), dq.yad, k);', 'k = k;'),
    ]):
        if kaynak.count(a) != 1:
            raise ValueError(a)
        f = d/'boz.kem'
        yaz(f, kaynak.replace(a, b))
        ll = d/'boz.ll'
        yaz(ll, kos('build/kurucu', '--llvm', '--tahliye', f))
        exe = bagla(d/'boz', [ll], 'K', '-O0')
        ir = kos(exe, '--llvm', KAYNAK)
        sp.run(['opt', '-passes=verify', '-disable-output', '-'], input=ir.encode(),
               timeout=20, check=True)
        if yapi(ir) != tuple(i != no for i in range(3)):
            raise ValueError((no, yapi(ir)))
        print(no+1, 'KIRMIZI', yapi(ir), flush=True)
        exe.unlink()
    for ad, ek in [('arm64', ''), ('x86_64-none', ''),
                   ('gizli', 'işlev g(x: sabitsüre<tam32>) -> sabitsüre<tam32> { ver x; }'),
                   ('zaman', 'gerçekzamanlı işlev z() -> tam32 { ver 1; }')]:
        yaz(f, oku(KAYNAK)+ek+'\n')
        arg = ['--llvm', *([] if ek else ['--mimari', ad]), f]
        once = kos(taban, *arg)
        if once != kos('build/kemgu', *arg) or not once.startswith('target triple'):
            raise ValueError(ad)
        print(ad, 'IR aynı', len(once.encode()), 'bayt')


if __name__ == '__main__':
    sinirla()
    with tempfile.TemporaryDirectory(dir='build', prefix='boz211-') as td:
        dene(Path(td), sys.argv[1])
