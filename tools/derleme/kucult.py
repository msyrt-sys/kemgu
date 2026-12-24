#!/usr/bin/env python3
"""Kusurlu üretken programını küçült: `main` gövdesinden aynı sonucu veren en az satırı bırakır.

    python3 tools/derleme/kucult.py build/uretken/u7.kem [--derleyici …] [--runtime …]"""
import argparse
from pathlib import Path
import re
import subprocess
import sys


def sonuc(a, metin, yol):
    yol.write_text(metin, encoding='utf-8')
    ll = yol.with_suffix('.ll')
    c = subprocess.run([a.derleyici, '--checkdump', str(yol)], capture_output=True, encoding='utf-8', timeout=30)
    if c.stdout.strip() != 'OK':
        return 'RET '+c.stdout.split('\t')[0]
    with ll.open('wb') as f:
        c = subprocess.run([a.derleyici, '--llvm', str(yol)], stdout=f, stderr=subprocess.PIPE, timeout=30)
    if c.returncode:
        return 'ÜRETİM'
    ikili = yol.with_suffix('.exe')
    c = subprocess.run(['clang', '-w', '-x', 'ir', str(ll), '-x', 'none', a.runtime, '-o', str(ikili), '-lm', '-lpthread'],
                       capture_output=True, encoding='utf-8', timeout=120)
    if c.returncode:
        s = next((x for x in c.stderr.split('\n') if 'error:' in x), '')
        return 'IR '+re.sub(r"[%@'][^ ]*", '', s.split('error:')[-1])
    try:
        r = subprocess.run([str(ikili)], capture_output=True, timeout=10).returncode
    except subprocess.TimeoutExpired:
        return 'ZAMAN'
    return 'DOĞRU' if r == 42 else 'YANLIŞ' if 0 < r < 42 else f'ÇÖKME {r}'


def parcalar(satir):
    """Dengeli deyim aralıkları, uzundan kısaya."""
    out = []
    for i in range(len(satir)):
        d = 0
        for j in range(i, len(satir)):
            d += satir[j].count('{')-satir[j].count('}')
            if d < 0:
                break
            if d == 0:
                out.append((i, j+1))
    return sorted(out, key=lambda x: x[0]-x[1])


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('dosya', type=Path)
    p.add_argument('--derleyici', default='build/codegen')
    p.add_argument('--runtime', default='build/kdl_runtime.o')
    a = p.parse_args()
    metin = a.dosya.read_text(encoding='utf-8')
    bas, govde = metin.split('işlev main() -> tam32 {\n')
    satir = govde.rstrip().split('\n')[:-1]
    yol = a.dosya.with_name(a.dosya.stem+'_k.kem')
    yaz = lambda s: bas+'işlev main() -> tam32 {\n'+'\n'.join(s)+'\n}\n'
    hedef = sonuc(a, metin, yol)
    if hedef == 'DOĞRU':
        sys.exit('program doğru, küçültülecek kusur yok')
    degisti = True
    while degisti:
        degisti = False
        for i, j in parcalar(satir):
            aday = satir[:i]+satir[j:]
            if sonuc(a, yaz(aday), yol) == hedef:
                satir, degisti = aday, True
                break
    yol.write_text(yaz(satir), encoding='utf-8')
    print(f'{hedef}\n'+'\n'.join(satir))


if __name__ == '__main__':
    main()
