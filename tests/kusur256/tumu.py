"""Kısa kapı. Bütün depo karşılaştırması eslik.py ile ayrı yürür."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import boz
import kapi
import kilavuz
import yarim


if __name__ == "__main__":
    cg = sys.argv[1]
    kapi.denetle(cg)
    kilavuz.denetle(cg)
    yarim.denetle(cg)
    boz.boz(cg)
    print("KUSUR256 OK")
