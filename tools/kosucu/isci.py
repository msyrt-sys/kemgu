"""Eşitlenen kaynağı doğrular ve yalnız atanmış GNU make kapılarını koşar."""
import argparse
import json
from pathlib import Path
import sys

from paket import dogrula
from takim import KOK, isci


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cikti", type=Path)
    p.add_argument("kaynak", type=json.loads)
    p.add_argument("kapilar", nargs="+")
    a = p.parse_args()
    try:
        dogrula(KOK, a.kaynak)
        return isci(KOK, a.cikti, a.kapilar, 4)
    except (OSError, ValueError) as hata:
        p.exit(1, f"Koşucu işçisi kırmızı: {hata}\n")


if __name__ == "__main__":
    sys.exit(main())
