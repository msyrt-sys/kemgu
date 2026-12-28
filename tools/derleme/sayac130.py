"""Adayın bütün ailelerdeki iş sayaçlarını ve gerçek programların dağılımını topla."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from olcum130 import bellek, kos, programlar
from olcum import AILE, HAZIRLIK, SAYAC, kur, say, yaz
from kapi import grafik


def tara(x, d, gercek):
    print("aile", "girdi", *SAYAC, HAZIRLIK, sep="\t")
    if gercek:
        grup = [(ad, yol, yol) for ad, yol in programlar()]
    else:
        grup = [(ad, n, yaz(d / ad / str(n), grafik(ad, n))) for ad in (*AILE, "çağrı")
                for n in (25, 50, 100, 200, 400)]
    for ad, etiket, yol in grup:
        (rc, cik, hata), _, _ = kos(x, ["--checkdump", yol], d)
        if rc or cik != b"OK\n":
            raise ValueError((yol, rc, cik[:100], hata[:100]))
        print(ad, etiket, *say(hata)[:-2], sep="\t", flush=True)


if __name__ == "__main__":
    bellek()
    with TemporaryDirectory(dir="build/oneri") as td:
        d = Path(td)
        tara(kur(d, Path(sys.argv[2])), d, {"aile": False, "gerçek": True}[sys.argv[1]])
