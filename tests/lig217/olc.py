"""Dalga 211 gibi AArch64 bloklarını say. Sayaçlı kopya saate girmez."""
import argparse
from array import array
from collections import Counter
import os
from pathlib import Path
import re
import subprocess as sp
import sys
import tempfile

from lig import CPU, ISLER, KOLLAR, bagla, calistir, cevir, hazirla, kem, kos, oku, yaz

BASLIK = ['iş', 'boy', 'n', 'karma']
OLCU = ['ns', 'KiB', 'komut']


def sayac(d, kol):
    # Tek iş parçacığı. x16, x17 ve NZCV korunur. Etiket veya kontrol
    # aktarımından sonra yeni blok başlar. Veri yönergeleri komut değildir.
    kod, bloklar = [], []
    yeni = True
    for satir in oku(d/(kol+'.s')).splitlines():
        s = satir.split('//')[0].strip()
        if s.endswith(':'):
            yeni = True
        elif s and not s.startswith('.'):
            if yeni:
                ofset = len(bloklar)*8
                kod.append(f"""    stp x16, x17, [sp, #-16]!
    adrp x16, say217+{ofset}
    add x16, x16, :lo12:say217+{ofset}
    ldr x17, [x16]
    add x17, x17, #1
    str x17, [x16]
    ldp x16, x17, [sp], #16""")
                bloklar.append([])
            bloklar[-1].append(' '.join(s.split()))
            yeni = bool(re.fullmatch(r'b(\.\w+|r|l|lr)?|[ct]bn?z|ret|brk', s.split()[0]))
        kod.append(satir)
    asm = d/(kol+'.say.s')
    yaz(asm, '\n'.join(kod)+'\n')
    c = d/(kol+'.say.c')
    yaz(c, f"""#include <stdio.h>
#include <stdint.h>
uint64_t say217[{len(bloklar)}];
__attribute__((destructor)) static void yaz(void) {{
    fwrite(say217, sizeof say217, 1, stderr);
}}
""")
    exe = d/(kol+'.say')
    kos('clang', *(['-march=native'] if kol == 'N' else []), asm, c,
        d/'kos.o', 'build/kdl_runtime.o', '-lm', '-o', exe)
    return exe, bloklar


def say(arac, ad, b, karma):
    exe, bloklar = arac
    p = sp.run([exe, str(ISLER.index(ad)), '0', exe.parent/f'{ad}{b}.bin'],
               check=True, capture_output=True, timeout=20)
    if p.stdout.decode().split()[1] != karma:
        raise ValueError((ad, b, p.stdout))
    siklik = array('Q', p.stderr)
    profil = Counter()
    for adet, blok in zip(siklik, bloklar, strict=True):
        if adet:
            for satir in blok:
                profil[satir] += adet
    if not profil:
        raise ValueError((ad, b, 'boş sayaç'))
    return profil


def oran(x, y):
    return f'{x/y:.4f}'


def baslik(kollar):
    return BASLIK+[k+'_'+a for k in kollar for a in OLCU]+[
        kollar[0]+'/'+k+'_'+a for k in kollar[1:] for a in OLCU]


def tablo(d, kaynaklar, isler=ISLER, boylar=range(3), tur=11):
    if os.uname().machine != 'aarch64' or tur < 9:
        raise ValueError('AArch64 ve en az dokuz tekrar gerekli')
    print('Dizin', d, 'CPU', CPU, 'tekrar', tur, 'yük', os.getloadavg(), file=sys.stderr)
    kollar = list(kaynaklar)
    exe, arac = {}, {}
    for k, ll in kaynaklar.items():
        exe[k] = bagla(d, k, cevir(d, k, ll))
        arac[k] = sayac(d, k)
        cevir(d, k, ll, llvm=True)
    print(*baslik(kollar), sep='\t', flush=True)
    for i, ad in enumerate(isler):
        for b in boylar:
            j = (i+b) % len(kollar)
            sonuc = {k: calistir(exe[k], ad, b, tur) for k in kollar[j:]+kollar[:j]}
            if len({v[:2] for v in sonuc.values()}) != 1:
                raise ValueError((ad, b, sonuc))
            n, karma = sonuc[kollar[0]][:2]
            satir = [ad, b, n, karma]
            olcu = {}
            for k in kollar:
                profil = say(arac[k], ad, b, karma)
                olcu[k] = [*sonuc[k][2:4], profil.total()]
                satir.extend(olcu[k])
                yaz(d/f'{ad}{b}.{k}.txt', ''.join(f'{v}\t{s}\n' for s, v in profil.most_common()))
            for k in kollar[1:]:
                satir.extend(oran(x, y) for x, y in zip(olcu[kollar[0]], olcu[k]))
            print(*satir, sep='\t', flush=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--tur', type=int, default=11)
    a = p.parse_args()
    d = Path(tempfile.mkdtemp(dir='build', prefix='olc217-'))
    hazirla(d)
    ll = kem(d)
    tablo(d, dict.fromkeys(KOLLAR, ll), tur=a.tur)
