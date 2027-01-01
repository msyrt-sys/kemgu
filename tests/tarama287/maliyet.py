"""Tek çekirdekte aynı beş taramanın IR üretimi ve nesne derlemesi."""
from pathlib import Path
import os
import subprocess as sp
import sys
import tempfile
from time import perf_counter_ns

from olc import KOK


def olc(d, araclar):
    if len(os.sched_getaffinity(0)) != 1:
        raise ValueError('taskset -c ile tek çekirdek seçin')
    print('aşama', 'kol', 'en_az_ns', 'bayt', sep='\t')
    for asama in ('llvm', 'nesne'):
        sureler = {k: [] for k in araclar}
        urun = {}
        for i in range(16):
            for k in (reversed(araclar) if i % 2 else araclar):
                f = d/(k+'.ll')
                komut = [araclar[k], '--llvm', KOK/'ornek.kem.in']
                if asama == 'nesne':
                    komut = ['clang', '-O2', '-c', f, '-o', '-']
                bas = perf_counter_ns()
                veri = sp.run(komut, check=True, capture_output=True, timeout=10).stdout
                ns = perf_counter_ns()-bas
                if not veri or veri != urun.setdefault(k, veri):
                    raise ValueError((k, asama))
                if asama == 'llvm':
                    f.write_bytes(veri)
                if i:
                    sureler[k].append(ns)
        for k in araclar:
            print(asama, k, min(sureler[k]), len(urun[k]), sep='\t')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory(dir='build', prefix='der287-') as td:
        olc(Path(td), {'T': sys.argv[1], 'K': sys.argv[2]})
