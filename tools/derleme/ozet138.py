"""Eşlenmiş örnekleri sıra ve başarı denetiminden sonra özetle."""
import csv
from collections import defaultdict
from statistics import median
import sys


def ozet(yol, n, tarihsel=False):
    grup = defaultdict(list)
    with open(yol, encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            k = (r["girdi"], r["kip"])
            i, j = divmod(len(grup[k]), 2)
            if (int(r["tur"]) != i or int(r["aday"]) != (i + j) % 2 or r["rc"] != "0"
                    or (not j and r["eşit"] != "-")
                    or (j and r["eşit"] != "1" and not (tarihsel and k[1] == "--llvm"))):
                raise ValueError(r)
            grup[k].append((int(r["aday"]), int(r["cpu_us"]), int(r["rss_KiB"])))
    if not grup:
        raise ValueError("ölçüm yok")
    for k, v in grup.items():
        if len(v) != 2 * n:
            raise ValueError((k, len(v)))
        a, b = [[(t, m) for i, t, m in v if i == j] for j in (0, 1)]
        oran = [y[0]/x[0] for x, y in zip(a, b)]
        yield (*k, *map(median, zip(*a)), *map(median, zip(*b)), round(median(oran), 4),
               sum(r < 1 for r in oran), max(m for t, m in b))


if __name__ == "__main__":
    for satir in ozet(sys.argv[1], int(sys.argv[2]), "--tarihsel" in sys.argv):
        print(*satir, sep="\t")
