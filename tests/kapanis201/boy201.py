"""Taban ikilisi ve kaynağı ile özderleme ve kod boyutu karşılaştırması."""
import os
from pathlib import Path
import resource
import statistics
import subprocess as sp
import sys
import tempfile

from denetle201 import DERLEYICI, sekiller
from olc import sinirla, yaz


def zaman(ikili, kaynak):
    once = resource.getrusage(resource.RUSAGE_CHILDREN)
    sp.run([ikili, "--llvm", "--tahliye", kaynak], stdout=sp.DEVNULL, check=True, timeout=180)
    son = resource.getrusage(resource.RUSAGE_CHILDREN)
    return son.ru_utime + son.ru_stime - once.ru_utime - once.ru_stime


def olc(d, eski, kaynak):
    cift = [(eski, kaynak), (DERLEYICI, "selfhost/codegen.kem")]
    boy = [Path(p).stat().st_size for p, _ in cift]
    print("İkili", boy, flush=True)
    for ad, kod, etkin in sekiller():
        p = d/"ornek.kem"
        yaz(p, kod)
        nesne = []
        for ikili, _ in cift:
            ir = sp.check_output([ikili, "--llvm", p], timeout=15)
            nesne.append(sp.check_output(["clang", "-O3", "-x", "ir", "-c", "-", "-o", "-"],
                                          input=ir, timeout=15))
        print(ad, *map(len, nesne), flush=True)
        if not etkin:
            assert nesne[0] == nesne[1], ad
    for ikili, yol in cift:
        zaman(ikili, yol)
    a, b = [], []
    for i in range(20):
        for j in (i % 2, 1 - i % 2):
            (a, b)[j].append(zaman(*cift[j]))
        print(i+1, a[-1], b[-1], flush=True)
    x, y = statistics.median(a), statistics.median(b)
    print("Ortanca CPU sn", x, y, "oran", y/x)
    assert boy[1] <= 1.01*boy[0] and y <= 1.01*x


if __name__ == "__main__":
    sinirla()
    os.sched_setaffinity(0, {max(os.sched_getaffinity(0))})
    with tempfile.TemporaryDirectory(dir="build") as td:
        olc(Path(td), *sys.argv[1:])
