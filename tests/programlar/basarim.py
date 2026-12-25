"""Aynı girdi ve tam stdout ile konak ölçümü. Yedi çiftin ortancası."""
import os
from pathlib import Path
import random
from statistics import median
import subprocess as sp
import tempfile
import time
from derle import derle, kos


def girdiler():
    r = random.Random(94)
    a = [str(i) for i in range(1000)]
    b = a.copy()
    r.shuffle(b)
    yield "desen", "a?b*c+" * 120 + "\n" + "abc" * 4000
    yield "fark", "\n".join(a) + "\x1e" + "\n".join(b)
    yield "sikistir", "+" + "".join(r.choices("abcdefghijklmnop", k=48000))
    yield "zaman", "7919 100000"
    yield "isin", "400 -70"


def olc(d, komut):
    yol = d / "rss"
    bas = time.perf_counter_ns()
    kos("/usr/bin/time", "-f", "%M", "-o", yol, *komut, stdout=sp.DEVNULL)
    sure = (time.perf_counter_ns() - bas) / 1e6
    return sure, int(yol.read_text(encoding="utf-8"))


def dene(d):
    c = d / "karsilik"
    kos("clang", "-std=c11", "-O2", "-Wall", "-Wextra", "-Werror", "-pthread",
        "tests/programlar/karsilik.c", "-o", c)
    # Kök hedefteki -O0 runtime ile -O2 C'yi karşılaştırma.
    for ad, veri in girdiler():
        kem = derle(d, ad, seviye="-O2", runtime=d / "rt.o")
        komut = [[kem, veri], [c, ad, veri]]
        x, y = [kos(*k, stdout=sp.PIPE).stdout for k in komut]
        if x != y or not x:
            raise ValueError((ad, len(x), len(y)))
        sonuc = [[], []]
        for i in range(7):
            for j in [i % 2, 1 - i % 2]:
                sonuc[j].append(olc(d, komut[j]))
        (kt, kb), (ct, cb) = [list(map(median, zip(*a))) for a in sonuc]
        print(f"{ad} {kt:.3f} {ct:.3f} {kt/ct:.2f} {kb} {cb} {kb/cb:.2f}", flush=True)
        if kt > 1.5*ct:
            veri = d / "perf.data"
            kos("perf", "record", "-q", "-e", "cpu-clock:u", "-o", veri, "--",
                *komut[0], stdout=sp.DEVNULL)
            rapor = kos("perf", "report", "--stdio", "--no-children", "--percent-limit", "1",
                        "-i", veri, stdout=sp.PIPE).stdout.decode()
            satirlar = [s.strip() for s in rapor.splitlines() if "[.]" in s]
            if not satirlar:
                raise ValueError("perf örnek vermedi")
            print("\n".join(satirlar[:6]))


if __name__ == "__main__":
    os.environ["DEBUGINFOD_URLS"] = ""
    with tempfile.TemporaryDirectory(dir="build") as td:
        d = Path(td)
        kos("clang", "-std=c11", "-O2", "-c", "runtime/kdl_runtime.c", "-o", d / "rt.o")
        dene(d)
