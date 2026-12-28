"""Aynı birleşik çekirdek üzerinde sayaçsız iki ürünle yedi AB/BA çifti."""
from pathlib import Path
import os
import statistics
import subprocess as sp
import sys
from deney121 import sinir


def olc(d, ad, kip):
    olcum = [[], []]
    kaynak = Path("build/oneri/taban") / (ad + ".kem")
    for tur in range(7):
        for i in ((0, 1) if tur % 2 == 0 else (1, 0)):
            komut = [str(("build/codegen", d / "k")[i]), kip, "--mimari", "x86_64-none", str(kaynak)]
            with open(os.devnull, "wb") as f:
                pid = os.posix_spawn(komut[0], komut, os.environ,
                                     file_actions=[(os.POSIX_SPAWN_DUP2, f.fileno(), 1)])
                _, durum, r = os.wait4(pid, 0)
            if durum:
                raise RuntimeError((komut, durum))
            olcum[i].append((r.ru_utime*1000, r.ru_maxrss))
    print(ad, kip, [[(round(min(x), 3), round(statistics.median(x), 3), round(max(x), 3))
                    for x in zip(*l)] for l in olcum], flush=True)


if __name__ == "__main__":
    d = Path(sys.argv[1])
    sinir(d, d / "k", "sinir")
    for ad in ("comb", "ic"):
        olc(d, ad, "--check")
    olc(d, "comb", "--llvm")
