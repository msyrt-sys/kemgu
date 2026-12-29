"""Sığ girdilerde süreç başlatma gürültüsünü aynı turdaki iki kopyayla ölç."""
import csv
import os
from pathlib import Path
import shutil
from statistics import median
import sys
from tempfile import TemporaryDirectory

from olcum138 import aile, bellek, hazirla, olc, yaz


def olcum(taban, aday, cpu, n):
    os.sched_setaffinity(0, {int(cpu)})
    with TemporaryDirectory(dir="build") as td:
        d = Path(td)
        bellek()
        hazirla(d)
        # Aynı uzunlukta özel yollar. İki kontrol kopyası aynı ikiliyi taşır.
        for i, x in enumerate((taban, aday, aday, taban)):
            shutil.copy(x, d / str(i))
        yollar = [yaz(d / "sifir", {"ana": "işlev main() -> tam32 { ver 0; }\n"}),
                  yaz(d / "tek", aile("yelpaze", 1))]
        print("tur", "modül", "kip", "A1", "B1", "B2", "A2", sep="\t")
        for i in range(int(n)):
            for j, p in enumerate(yollar):
                for kip in ("--check", "--llvm"):
                    v = [0] * 4
                    once = None
                    # ABBA dizisini her turda bir konum döndür.
                    for k in range(4):
                        m = (i+k) % 4
                        bellek()
                        sonuc, v[m], _ = olc(d / str(m), [kip, p], d)
                        if (sonuc[0] or not sonuc[1] or sonuc[2]
                                or (once is not None and once != sonuc)):
                            raise ValueError((i, p, kip, m))
                        once = sonuc
                    print(i, j, kip, *v, sep="\t", flush=True)


def ozet(yol):
    with open(yol, encoding="utf-8", newline="") as f:
        veri = list(csv.DictReader(f, delimiter="\t"))
    for j in ("0", "1"):
        for kip in ("--check", "--llvm"):
            grup = [r for r in veri if r["modül"] == j and r["kip"] == kip]
            if (not grup or len(grup) % 4 or
                    [int(r["tur"]) for r in grup] != list(range(len(grup)))):
                raise ValueError((j, kip))
            v = [[int(r[k]) for k in ("A1", "B1", "B2", "A2")] for r in grup]
            fark = [(b+c-a-d)/2 for a, b, c, d in v]
            gurultu = [abs(a-d) for a, b, c, d in v] + [abs(b-c) for a, b, c, d in v]
            print(j, kip, len(v), median((a+d)/2 for a, b, c, d in v),
                  median((b+c)/2 for a, b, c, d in v), median(fark), median(gurultu), sep="\t")


if __name__ == "__main__":
    if sys.argv[1] == "özet":
        ozet(sys.argv[2])
    else:
        olcum(*sys.argv[1:])
