"""Belgeden üretilen programları gerçek derleyiciyle karşılaştır."""
import argparse
from collections import Counter
from pathlib import Path
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tools.belge.gramer150 import BELGE, oku, taniklar
from tools.derleme.gramer150_derleyici import Derleyici


def uret(kurallar, der, tablo=False):
    programlar = {}
    sayilar = Counter()
    for dal, kaynak in taniklar(kurallar):
        programlar.setdefault(kaynak, []).append(dal)
        sayilar[dal.split(":")[0].split(".")[0]] += 1
    if set(sayilar) != kurallar.keys():
        raise ValueError("Tanıksız üretim")
    hatalar = []
    for kaynak, dallar in programlar.items():
        red = der.dene(kaynak)
        if red:
            hatalar.append((dallar, kaynak, sorted(red)))
        if tablo:
            for dal in dallar:
                print(dal, ",".join(sorted(red)) or "kabul", kaynak, sep="\t")
    if hatalar:
        raise ValueError(f"Belgeden derleyiciye {len(hatalar)} fark: {hatalar}")
    print(f"{len(sayilar)} üretim, {sum(sayilar.values())} dal, {len(programlar)} ayrı program geçti.",
          file=sys.stderr)
    return programlar


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--tablo", action="store_true", help="Dal, sonuç ve kaynak olarak TSV yaz")
    args = p.parse_args()
    kurallar = oku(BELGE.read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory(dir="build") as td:
        der = Derleyici(td)
        der.dogrula()
        uret(kurallar, der, args.tablo)


if __name__ == "__main__":
    main()
