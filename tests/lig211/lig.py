"""Bütün süreç için wait4. Sayaçlı kopya zamanlamaya girmez."""
import argparse
import json
import os
from pathlib import Path
import re
import resource
import statistics
import subprocess as sp
import tempfile
from time import monotonic_ns

KOK = Path(__file__).resolve().parent
RUNTIME = Path('build/kdl_runtime.o')
ARM = os.uname().machine in ('aarch64', 'arm64')
CLANG = ['clang', '-mcpu=native' if ARM else '-march=native', '-ffp-contract=off']
CPU = max(os.sched_getaffinity(0))
SONUC = {}


def oku(p):
    return p.read_text(encoding='utf-8')


def yaz(p, s):
    p.write_text(s, encoding='utf-8', newline='')


for satir in oku(KOK/'beklenen.tsv').splitlines()[1:]:
    ad, n, deger = satir.split()
    SONUC.setdefault(ad, {})[int(n)] = deger + '\n'
if len(SONUC) != 15 or any(len(nn) != 3 for nn in SONUC.values()):
    raise ValueError('15 × 3 örnek gerekli')


def sinirla():
    alt, ust = resource.getrlimit(resource.RLIMIT_AS)
    resource.setrlimit(resource.RLIMIT_AS, (min(2 << 30, alt) if alt > 0 else 2 << 30, ust))
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))


def kos(*cmd, **kw):
    return sp.run(cmd, check=True, encoding='utf-8', stdout=sp.PIPE, timeout=60, **kw).stdout


def uret(d, ad, kip, derleyici='build/kemgu', kaynak=None):
    if kip in ('C', 'R'):
        return ['-std=c11', '-DKISIT=restrict' if kip == 'R' else '-DKISIT=', KOK/(ad+'.c')]
    kem = kaynak or KOK/((ad if kip == 'K' else 'hizli/'+ad)+'.kem.in')
    kos(derleyici, '--check', kem)
    ll = d/(ad+kip+'.ll')
    yaz(ll, kos(derleyici, '--llvm', kem))
    return [ll]


def bagla(exe, kaynak, kip, opt='-O3', ek=()):
    rt = [] if kip in ('C', 'R') else [RUNTIME]
    kos(*CLANG, opt, *kaynak, *rt, *ek, '-lm', '-o', exe)
    return exe


def dogrula(ad, n, s):
    if s != SONUC[ad][n]:
        raise ValueError((ad, n, s, SONUC[ad][n]))


def ornek(d, ad, kip, n, say=False):
    cpu = str(CPU) if kip != 'P' else f'{CPU-1},{CPU}'
    yol = d/(ad+kip+('.say' if say else ''))
    bas = monotonic_ns()
    p = sp.run(['taskset', '-c', cpu, d/'saat', yol, str(n)], check=True,
               capture_output=True, encoding='utf-8', timeout=40)
    duvar = (monotonic_ns()-bas)//1000
    dogrula(ad, n, p.stdout)
    *veri, zaman = p.stderr.splitlines()
    u, s, rss = map(int, zaman.split())
    if say:
        return list(map(int, veri))
    if veri or u+s <= 0 or rss <= 0:
        raise ValueError((yol, n, p.stderr))
    return u+s, rss, duvar


def sayac(d, ad, kip, kaynak):
    # AArch64: her etiket ve dallanmadan sonra yeni blok. Yığın ve NZCV korunur.
    # Satır başındaki adres yönergeleri ve yorumlar komut değildir.
    asm = d/(ad+kip+'.s')
    kos(*CLANG, '-O3', '-S', *kaynak, '-o', asm)
    kod = []
    bloklar = []
    yeni = True
    for satir in oku(asm).splitlines():
        s = satir.split('//')[0].strip()
        if s.endswith(':'):
            yeni = True
        elif s and not s.startswith('.'):
            if yeni:
                ofset = 8*len(bloklar)
                kod.append(f'''    stp x16, x17, [sp, #-16]!
    adrp x16, say211+{ofset}
    add x16, x16, :lo12:say211+{ofset}
    mov x17, #1
    stadd x17, [x16]
    ldp x16, x17, [sp], #16''')
                bloklar.append([])
            bloklar[-1].append(' '.join(s.split()))
            yeni = bool(re.fullmatch(r'b(\.\w+|r)?|[ct]bn?z|ret|brk', s.split()[0]))
        kod.append(satir)
    kopya = d/(ad+kip+'.say.s')
    yaz(kopya, '.arch armv8.2-a+lse\n'+'\n'.join(kod)+'\n')
    c = d/'say.c'
    yaz(c, f'''#include <stdio.h>
unsigned long say211[{len(bloklar)}];
__attribute__((destructor)) static void sonuc(void) {{
    for (int i = 0; i < {len(bloklar)}; ++i) fprintf(stderr, "%lu\\n", say211[i]);
}}
''')
    bagla(d/(ad+kip+'.say'), [kopya, c], kip)
    return bloklar


def tablo(d, derleyici, tur):
    kos('clang', '-O2', 'tools/hiz/sayac.c', '-o', d/'saat')
    for ad, boylar in SONUC.items():
        kipler = ['C', 'R', 'K']
        if (KOK/'hizli'/(ad+'.kem.in')).exists():
            kipler.append('P' if ad == 'mandelbrot' else 'V')
        blok = {}
        for kip in kipler:
            kaynak = uret(d, ad, kip, derleyici)
            bagla(d/(ad+kip), kaynak, kip)
            blok[kip] = sayac(d, ad, kip, kaynak)
        for n in boylar:
            veri = {k: [] for k in kipler}
            for i in range(tur+1):
                j = i % len(kipler)
                for k in kipler[j:]+kipler[:j]:
                    zaman = ornek(d, ad, k, n)
                    if i:
                        veri[k].append(zaman)
            zamanlar = []
            duvarlar = []
            satir = [ad, n, SONUC[ad][n].strip()]
            for k in kipler:
                say = ornek(d, ad, k, n, True)
                toplam = sum(a*len(b) for a, b in zip(say, blok[k], strict=True))
                if toplam <= 0:
                    raise ValueError((ad, k))
                if n == max(boylar):
                    yaz(d/(ad+k+'.json'), json.dumps(list(zip(say, blok[k]))))
                cpu, rss, duvar = zip(*veri[k])
                duvarlar.append(statistics.median(duvar))
                zamanlar.append(statistics.median(cpu))
                satir.extend([zamanlar[-1], max(rss), toplam])
            if len(kipler) == 3:
                satir.extend(['-']*3)
            satir += [round(zamanlar[0]/zamanlar[2], 5),
                      kipler[3] if len(kipler)>3 else '-',
                      round(zamanlar[0]/zamanlar[3], 5) if len(kipler)>3 else '-']
            if len(kipler) > 3:
                satir.extend([duvarlar[0], duvarlar[3], round(duvarlar[0]/duvarlar[3], 5)])
            else:
                satir.extend(['-']*3)
            print(*satir, sep='\t', flush=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--derleyici', default='build/kemgu')
    p.add_argument('--tur', type=int, default=7)
    a = p.parse_args()
    if not ARM:
        p.error('Makine kodu sayacı AArch64 ve LSE gerektirir')
    if a.tur < 1 or a.tur % 2 == 0:
        p.error('Pozitif tek sayıda tur gerekli')
    sinirla()
    d = Path(tempfile.mkdtemp(dir='build', prefix='lig211-'))
    import sys
    print(d, CPU, file=sys.stderr)
    print('iş', 'boy', 'sonuç', *(k+'_'+x for k in 'CRKH' for x in ('µs', 'KiB', 'komut')),
          'C/K', 'hızlı', 'C/H', 'C_duvar_µs', 'H_duvar_µs', 'C/H_duvar', sep='\t')
    tablo(d, a.derleyici, a.tur)
