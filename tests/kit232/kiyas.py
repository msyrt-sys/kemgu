"""Lig 215'in C karşılıkları, dönen sıra ve çağrı başına en kısa CPU süresi."""
import argparse
from pathlib import Path
import math
import os
import re
import subprocess as sp
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lig215"))
from olcum import BOYLAR, GRUP, kur, lig, yuk

TABAN = "6f1a5b87fd79b8157bf832715793b1175760b441"


def olc(d, desen, surec):
    print("iş\tbayt\tC_ns\ttaban_ns\tson_ns\tC/son_%\ttaban/son")
    for grup, isler in GRUP.items():
        adlar = [ad for ad in isler.split() if re.search(desen, ad)]
        if not adlar:
            continue
        exe = kur(d, grup, adlar)
        en_az = {(ad, n): [math.inf]*3 for ad in adlar for n in BOYLAR}
        for _ in range(surec):
            kalan = set(en_az)
            for s in sp.check_output([exe], cwd=d, encoding="utf-8", timeout=90).splitlines():
                ad, boy, c, yeni, eski, _sayac = s.split()
                k = ad, int(boy)
                kalan.remove(k)
                v = list(map(float, (c, eski, yeni)))
                if not all(math.isfinite(x) and x > 0 for x in v):
                    raise ValueError(s)
                en_az[k] = list(map(min, en_az[k], v))
            if kalan:
                raise ValueError(kalan)
        for (ad, n), (c, e, y) in en_az.items():
            print(ad, yuk(ad, n), c, e, y, f"{100*c/y:.2f}", f"{e/y:.3f}", sep="\t", flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--taban", default=TABAN)
    p.add_argument("--desen", default=".")
    p.add_argument("--surec", type=int, default=15, help="Lig 215 için 3, kısa örnekler için 15")
    a = p.parse_args()
    if a.surec < 1:
        p.error("En az bir süreç gerekli")
    lig.sinirla()
    lig.TABAN = a.taban
    if hasattr(os, "sched_getaffinity"):
        os.sched_setaffinity(0, {max(os.sched_getaffinity(0))})
        print(os.sched_getaffinity(0), os.getloadavg(), file=sys.stderr)
    with tempfile.TemporaryDirectory(dir="build", prefix="olc232-") as dizin:
        olc(Path(dizin), a.desen, a.surec)
