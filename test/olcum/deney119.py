"""Elle çalıştırılan yük deneyi. Argüman derleme_harness.sh ile üretilen comb.kem."""

import argparse
from contextlib import contextmanager
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from derleme import hizli_cekirdekler, sabit_hatalari


@contextmanager
def yuk(adet):
    surecler = []
    try:
        for _ in range(adet):
            # Üst süreç kesilirse yük üreticisi kendi kendine de sonlanır.
            kod = f"import os\nwhile os.getppid() == {os.getpid()}:\n    sum(range(50000))"
            surecler.append(subprocess.Popen([sys.executable, "-c", kod]))
        yield
    finally:
        for p in surecler:
            p.terminate()
        for p in surecler:
            p.wait()


def dene(kabuk, adet):
    with TemporaryDirectory(dir="build", prefix="yuk119-") as td:
        d = Path(td)
        yavas = d/"yavas"
        subprocess.run(["clang", "-O2", "-std=c11", "-Wall", "-Wextra", "-Werror",
                        "test/olcum/yavas119.c", "-o", yavas], check=True)
        print(hizli_cekirdekler(), "ek yük", adet, flush=True)
        with yuk(adet):
            for komut in ("build/codegen", yavas):
                sonuc = sabit_hatalari(kabuk, d, derleyici=komut)
                print(komut, "yük", os.getloadavg(), sonuc, flush=True)
                if komut == yavas:
                    if not all(any(kip in s for s in sonuc) for kip in ("--llvm", "--check")):
                        raise ValueError("Yüzde 15 ek iş yakalanmadı")
                elif sonuc:
                    raise ValueError("Aynı derleyici yanlış reddedildi")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("kabuk", type=Path)
    p.add_argument("--yuk", type=int, choices=range(13), default=0)
    a = p.parse_args()
    dene(a.kabuk, a.yuk)
