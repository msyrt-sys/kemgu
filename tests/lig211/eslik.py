"""Üç boyun tamamında K, C, restrict ve hızlı sürümlerin sonuçlarını doğrula."""
import os
from pathlib import Path
import re
import subprocess as sp
import tempfile
from lig import CLANG, KOK, SONUC, bagla, dogrula, kos, oku, uret, yaz

ASAN = ['-O1', '-fsanitize=address,undefined', '-fno-omit-frame-pointer', '-fno-sanitize-recover=all']


def aracla(ll):
    # Yalnız bağlama bayrağı IR işlevlerinin yüklerini araçlamaz.
    ir, say = re.subn(r'^(define .*?\)) (.*)\{$', r'\1 \2sanitize_address {', oku(ll), flags=re.M)
    if not say or say != ir.count('\ndefine '):
        raise ValueError((ll, say))
    hedef = ll.with_suffix('.asan.ll')
    yaz(hedef, ir)
    return hedef


def eslik(d):
    rt = d/'rt.o'
    kos(*CLANG, *ASAN, '-c', 'runtime/kdl_runtime.c', '-o', rt)
    adet = 0
    for ad, nn in SONUC.items():
        kipler = ['K', 'C', 'R']
        if (KOK/'hizli'/(ad+'.kem.in')).exists():
            kipler.append('H')
        for k in kipler:
            kaynak = uret(d, ad, k)
            for opt in ['-O0', '-O2', '-O3', 'ASan']:
                exe = d/(ad+k+opt)
                ek = ['prlimit', '--as=2147483648', '--']
                if opt == 'ASan':
                    # ASan geniş bir sanal gölge ayırır, fiziksel bellek sınırını kendi izler.
                    ek = []
                    girdi = kaynak if k in 'CR' else [aracla(kaynak[0]), rt]
                    kos(*CLANG, *ASAN, *girdi, '-lm', '-o', exe)
                else:
                    bagla(exe, kaynak, k, opt)
                for n in nn:
                    p = sp.run([*ek, exe, str(n)], capture_output=True, encoding='utf-8',
                               env=dict(os.environ, ASAN_OPTIONS='hard_rss_limit_mb=1536:detect_leaks=1'),
                               timeout=40)
                    if p.returncode or p.stderr:
                        raise ValueError((ad, n, k, opt, p.returncode, p.stderr))
                    dogrula(ad, n, p.stdout)
                    adet += 1
            print(ad, k, '12 eşlik geçti', flush=True)
    print(adet, 'eşlik geçti')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory(dir='build', prefix='eslik211-') as td:
        eslik(Path(td))
