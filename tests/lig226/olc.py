"""Dalga 215'in değişmeyen üç kolu. Türü bilinen küme ayrı deneydir."""
import argparse
import os
from pathlib import Path
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lig215"))
import olcum


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--taban", default="4d70845659b92a50bb3254c8a5133867e7d5534b")
    p.add_argument("--desen", default=".")
    p.add_argument("--gruplu", action="store_true")
    a = p.parse_args()
    lig = olcum.lig
    lig.sinirla()
    lig.TABAN = a.taban
    if a.gruplu:
        lig.GRUP["dizi"] += " gruplu"
        _, *kalan = olcum.IS["dizi.benzersiz"]
        olcum.IS["gruplu.grup_benzersiz"] = ("ver grup_benzersiz(x);", *kalan)
        olcum.GRUP = {"dizi": "gruplu.grup_benzersiz"}
    if hasattr(os, "sched_getaffinity"):
        os.sched_setaffinity(0, {max(os.sched_getaffinity(0))})
        print(os.sched_getaffinity(0), os.getloadavg(), file=sys.stderr)
    with tempfile.TemporaryDirectory(dir="build", prefix="lig226-") as d:
        olcum.olc(Path(d), a.desen)
