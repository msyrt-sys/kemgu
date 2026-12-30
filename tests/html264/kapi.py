"""Üretim modüllerini tek kullanımlık bir dizinde derle."""
from itertools import zip_longest
from subprocess import run
from tempfile import TemporaryDirectory
from pathlib import Path
import duzen as d


def derle(w, ad, kaynak=None, ek=()):
    kaynak = kaynak or d.KOK / (ad+'.kem.in')
    ikili = w / ad
    ir = ikili.with_suffix('.ll')
    run(['build/codegen', '--check', kaynak], check=True)
    with ir.open('wb') as f:
        run(['build/codegen', '--llvm', kaynak], check=True, stdout=f)
    run(['clang', '-O2', '-x', 'ir', ir, *ek, '-x', 'none', 'build/kdl_runtime.o',
         'build/kdl_runtime_mmio.o', '-o', ikili], check=True)
    return ikili


def bekle(o):
    yield o.baslik
    yield from o.bag
    for ad, i in o.capa:
        yield ad
        yield str(i)
    for c, b, bag in o.harf:
        yield from map(str, (ord(c), b, bag))
    for en in d.EN:
        for i, j in o.satirlar(en):
            yield str(i)
            yield str(j)


def duzen(w):
    d.denetle()
    ikili = derle(w, 'oku')
    hata = []
    for ad, s in d.sayfalar():
        r = run([ikili], input=s.encode(), stdout=-1, check=True, timeout=3)
        for i, (a, b) in enumerate(zip_longest(bekle(d.Duzen(s)), r.stdout.decode().splitlines())):
            if a != b:
                hata.append((ad, i, a, b))
                break
    print('HTML264 düzen', len(hata), 'fark', hata[:5])
    assert not hata


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    with TemporaryDirectory(dir='build', prefix='html264-') as td:
        duzen(Path(td))
