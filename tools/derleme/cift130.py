"""Sabit işlemcide AB, BA sıralı denetimler. stdout ham TSV."""
from collections import defaultdict
import os
from statistics import median
from pathlib import Path
from tempfile import TemporaryDirectory
import sys

from olcum130 import kos, programlar


def cift(taban, aday, kabuk, cpu, n):
    os.sched_setaffinity(0, {cpu})
    grup = [("kabuk", kabuk, ["--mimari", "x86_64-none"])]
    grup += [(str(p), p, []) for ad, p in programlar() if ad == "stdlib"]
    if len(grup) != 6:
        raise ValueError(grup)
    print("girdi", "çift", "aday", "cpu_us", "rss_KiB", sep="\t", flush=True)
    with TemporaryDirectory(dir="build/oneri") as td:
        for i in range(n):
            for ad, p, ek in grup:
                once = None
                for k in (i % 2, 1 - i % 2):
                    sonuc, sure, rss = kos((taban, aday)[k], ["--check", *ek, p], Path(td))
                    if (sonuc[0] or sonuc[2] or not sonuc[1].startswith(b"OK: ")
                            or (once is not None and once != sonuc)):
                        raise ValueError((ad, i, once, sonuc))
                    once = sonuc
                    print(ad, i, k, sure, rss, sep="\t", flush=True)


def ozet(p):
    satir = p.read_text(encoding="utf-8").splitlines()
    if satir[0].split() != ["girdi", "çift", "aday", "cpu_us", "rss_KiB"]:
        raise ValueError(p)
    grup = defaultdict(list)
    for s in satir[1:]:
        ad, *v = s.split("\t")
        grup[ad].append(tuple(map(int, v)))
    if set(grup) != {"kabuk", *(str(p) for tur, p in programlar() if tur == "stdlib")}:
        raise ValueError("girdi kümesi değişti")
    for ad, deger in grup.items():
        if [(i, j) for i, j, _, _ in deger] != [(i, j) for i in range(41) for j in (i % 2, 1-i % 2)]:
            raise ValueError((ad, "eksik veya sırasız çift"))
        taban = [(t, r) for _, j, t, r in deger if not j]
        aday = [(t, r) for _, j, t, r in deger if j]
        oran = [b[0]/a[0] for a, b in zip(taban, aday)]
        print(ad, *(median(x) for x in zip(*taban)), *(median(x) for x in zip(*aday)),
              f"{median(oran):.4f}", sum(r < 1 for r in oran), sep="\t")


if __name__ == "__main__":
    if sys.argv[1] == "özet":
        ozet(Path(sys.argv[2]))
    else:
        cift(*map(Path, sys.argv[1:4]), int(sys.argv[4]), int(sys.argv[5]))
