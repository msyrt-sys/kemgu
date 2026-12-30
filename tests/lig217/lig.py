"""Ortak derleme ve eşlik. Kökten, sinirli.sh içinde çalıştırılır."""
from pathlib import Path
import os
import subprocess as sp
import tempfile
from girdi import ISLER, ornek

KOK = Path(__file__).resolve().parent
CPU = max(os.sched_getaffinity(0)) if hasattr(os, 'sched_getaffinity') else 0
BAYRAK = ['-O3', '-ffp-contract=off', '-Wno-override-module']


def oku(p):
    return p.read_text(encoding='utf-8')


def yaz(p, s):
    p.write_text(s, encoding='utf-8', newline='')


def kos(*komut):
    return sp.run(komut, check=True, stdout=sp.PIPE, encoding='utf-8', timeout=40).stdout


def kem(d, kod=None, ad='K'):
    f = d/(ad+'.kem')
    yaz(f, kod if kod is not None else kaynak())
    kos('build/kemgu', '--check', f)
    ll = d/(ad+'.ll')
    yaz(ll, kos('build/kemgu', '--llvm', f))
    return ll


def kaynak():
    return '\n'.join(oku(p) for p in sorted(KOK.glob('*.kem.in')))


def hazirla(d, boylar=range(3), isler=ISLER):
    if len(set(ISLER)) != 34:
        raise ValueError('34 ayrı iş gerekli')
    bildirim = ''.join(f'extern int32_t {ad}(KdlBolge *, Dizi *, Dizi *, Dizi *, Dizi *, Dizi *, int32_t);\n'
                       for ad in ISLER)
    yaz(d/'isler.h', bildirim+'static Is isler[] = {'+', '.join(ISLER)+'};\n')
    kos('clang', '-O3', '-std=c11', '-Iruntime', '-I', d, '-c', KOK/'kos.c', '-o', d/'kos.o')
    for ad in isler:
        for b in boylar:
            (d/f'{ad}{b}.bin').write_bytes(ornek(ad, b))


def bagla(d, ad, dosya):
    exe = d/ad
    kos('clang', *BAYRAK, *(['-march=native'] if ad.startswith('N') else []), dosya, d/'kos.o', 'build/kdl_runtime.o', '-lm', '-o', exe)
    return exe


def calistir(exe, ad, b, tur=0, dosya=None):
    komut = ['taskset', '-c', str(CPU)] if tur else []
    p = sp.run([*komut, exe, str(ISLER.index(ad)), str(tur), dosya or exe.parent/f'{ad}{b}.bin'],
               capture_output=True, encoding='utf-8', timeout=10)
    if p.returncode or p.stderr:
        raise ValueError((exe.name, ad, b, p.returncode, p.stderr, p.stdout))
    n, karma, ns, kb, say = p.stdout.split()
    if tur and min(int(ns), int(kb)) <= 0:
        raise ValueError(p.stdout)
    return int(n), karma, int(ns), int(kb), int(say)


KOLLAR = ('K', 'C', 'CPP', 'N')


def cevir(d, kol, ll, llvm=False):
    hedef = d/(kol+('.opt.ll' if llvm else '.s'))
    if kol in ('C', 'CPP', 'N'):
        kip = ['clang++', '-std=c++20', '-x', 'c++'] if kol == 'CPP' else ['clang', '-std=c11', '-x', 'c']
        if kol == 'N':
            kip.append('-march=native')
        kip.append(KOK/'karsilik.h')
    else:
        kip = ['clang', ll]
    kos(*kip, *BAYRAK, '-S', *(['-emit-llvm'] if llvm else []), '-o', hedef)
    return hedef


def kollar(d):
    ll = kem(d)
    return {kol: bagla(d, kol, cevir(d, kol, ll)) for kol in KOLLAR}


def eslik(exe, boylar=range(3)):
    for ad in ISLER:
        for b in boylar:
            if len({calistir(f, ad, b)[1] for f in exe.values()}) != 1:
                raise ValueError((ad, b))
    print(f'EŞLİK {len(ISLER)} × {len(boylar)} × {len(exe)}', flush=True)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory(dir='build', prefix='lig217-') as td:
        d = Path(td)
        hazirla(d)
        eslik(kollar(d))
