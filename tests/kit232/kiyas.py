"""Lig 215'in C karşılıkları, dönen sıra ve çağrı başına en kısa CPU süresi."""
import argparse
from pathlib import Path
import os
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lig215"))
from olcum import lig, olc

TABAN = "6f1a5b87fd79b8157bf832715793b1175760b441"


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--taban", default=TABAN)
    p.add_argument("--desen", default=".")
    a = p.parse_args()
    lig.sinirla()
    lig.TABAN = a.taban
    if hasattr(os, "sched_getaffinity"):
        os.sched_setaffinity(0, {max(os.sched_getaffinity(0))})
        print(os.sched_getaffinity(0), os.getloadavg(), file=sys.stderr)
    with tempfile.TemporaryDirectory(dir="build", prefix="olc232-") as dizin:
        olc(Path(dizin), a.desen)
