"""İlk turda en az ilerleyen üç tekil girdide ikili ve sekizli açmayı dene."""
import csv
from pathlib import Path
import subprocess as sp
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dokum import islevler, kur, lig, metin, olc, yaz


def sec():
    with Path("docs/drivers/codex277_adim.tsv").open(encoding="utf-8", newline="") as f:
        oran = [(int(s["de"]) / int(s["ilk"]), s["girdi"])
                for s in csv.DictReader(f, delimiter="\t") if s["girdi"] != "lig"]
    if len(oran) != 37:
        raise ValueError("Eksik ilk tur")
    return [ad for _, ad in sorted(oran, reverse=True)[:3]]


def ac(s, fn, n):
    i = s.index("    iken i <= n - 4 {", s.index("işlev " + fn + "("))
    j = s.index("    iken i < n {", i)
    satir = s[i:j].splitlines()[1]
    if satir.count("(s, i)") != 1:
        raise ValueError(fn)
    govde = [satir.replace("(s, i)", f"(s, i + {k})") if k else satir for k in range(n)]
    yeni = "\n".join([f"    iken i <= n - {n} {{", *govde, f"        i = i + {n};", "    }", ""])
    if n == 4 and s[i:j] != yeni:
        raise ValueError("Kaynak değişti")
    return s[:i] + yeni + s[j:]


def tur(d):
    secim = sec()
    girdiler = dict(lig(d))
    print("tur", "grup", "iş", "toplam", "fh_ozet", "yaz_str", sep="\t")
    for no, n in enumerate((4, 2, 8), 1):
        s = metin(Path("selfhost/codegen.kem"))
        for fn in ("fh_ozet", "yaz_str"):
            s = ac(s, fn, n)
        yaz(d/"tur.kem", s)
        ir = sp.check_output(["build/kurucu", "--llvm", "--tahliye", d/"tur.kem"])
        adlar = kur(d, ir.decode("utf-8"))
        for ad in [*secim, "lig"]:
            v = islevler(olc(d, adlar, girdiler[ad]))
            print(no, n, ad, sum(v.values()), v["fh_ozet"], v["yaz_str"], sep="\t", flush=True)


if __name__ == "__main__":
    with TemporaryDirectory(dir="build", prefix="tur277-") as td:
        tur(Path(td))
