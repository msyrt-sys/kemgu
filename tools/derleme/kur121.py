"""Tek bir izlenmeyen kopyaya verilen yamaları sırayla uygula ve sabit noktayı karşılaştır."""
from pathlib import Path
import argparse
import subprocess as sp
import time


def kos(*k, **sec):
    while int(Path("/proc/meminfo").read_text().split("MemAvailable:")[1].split()[0]) < 10485760:
        time.sleep(10)
    sp.run(k, check=True, **sec)


def kur():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("ad")
    p.add_argument("yama", nargs="+")
    kip = p.add_mutually_exclusive_group()
    kip.add_argument("--lto", action="store_true")
    kip.add_argument("--o1", action="store_true")
    a = p.parse_args()
    if not a.ad.isalnum():
        p.error("Dizin için yalnız harf ve rakam kullanın")
    d = Path("build/oneri") / a.ad
    d.mkdir(parents=True, exist_ok=False)
    s = d / "codegen.kem"
    s.write_bytes(Path("selfhost/codegen.kem").read_bytes())
    for ad in a.yama:
        with (Path("docs/drivers/codex121") / (ad + ".patch")).open("rb") as yama:
            kos("patch", "--fuzz=0", s, stdin=yama)
    rt = d / "rt.o"
    kos("clang", "-O2", "-c", "runtime/kdl_runtime.c", "-o", rt)
    k = d / "k"
    for i in range(1, 4):
        ir = d / f"{i}.ll"
        with ir.open("wb") as f:
            kos("build/codegen" if i == 1 else k, "--llvm", "--tahliye", s, stdout=f)
        print("IR", i, ir.stat().st_size, flush=True)
        if i == 3:
            kos("cmp", d / "2.ll", ir)
            break
        k.unlink(missing_ok=True)
        if a.lto and i == 2:
            kos("clang", "-O2", "-flto", "-x", "ir", ir, "-x", "none", "build/kdl_runtime_lto.o", "-o", k)
        else:
            kos("clang", "-O1" if a.o1 and i == 2 else "-O0", ir, rt, "-o", k)
    kos("python3", "-B", "tools/derleme/oneri121.py", "build/codegen", k)


if __name__ == "__main__":
    kur()
