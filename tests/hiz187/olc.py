"""En az 50 ms işlemci süresi, dönüşümlü sıra, yedi turun en iyisi."""
import os
from pathlib import Path
import subprocess as sp
import tempfile

from ortak import derle

IS = {"json": ["dizgi", "sayı dizisi"], "arama": ["üç bayt", "tek bayt", "say"],
      "regex": ["sabit sınıf"], "kesir": ["kısa", "geniş üs"]}


def kos(exe, kem, kip, n):
    s = sp.check_output([exe, str(kem), str(kip), str(n)], timeout=30)
    return list(map(float, s.split()))


def olc(d):
    for ad, kipler in IS.items():
        eski = derle(d, ad, eski=True, kosucu="olc.c")
        yeni = derle(d, ad, kosucu="olc.c")
        for kip, isim in enumerate(kipler):
            ikililer = [(eski, 0), (eski, 1), (yeni, 1)]
            tur = [[], [], []]
            for i in range(7):
                for j in range(3):
                    k = (i+j) % 3
                    n = 256
                    while True:
                        sure, hiz = kos(*ikililer[k], kip, n)
                        if sure >= 0.05:
                            break
                        n *= min(32, max(2, int(0.07 / max(sure, 0.0001))))
                    tur[k].append(hiz)
            print(ad, isim, [max(t) for t in tur], "MB/sn", tur, flush=True)


if __name__ == "__main__":
    # Karma çekirdeklerde kiplerin farklı hız sınıflarında koşmasını önle.
    def kapasite(i):
        p = Path(f"/sys/devices/system/cpu/cpu{i}/cpu_capacity")
        return int(p.read_text(encoding="ascii")) if p.exists() else 0
    cpu = max(os.sched_getaffinity(0), key=kapasite)
    os.sched_setaffinity(0, {cpu})
    print(os.uname().machine, cpu, os.getloadavg(), flush=True)
    with tempfile.TemporaryDirectory(dir="build") as td:
        olc(Path(td))
    print(os.getloadavg())
