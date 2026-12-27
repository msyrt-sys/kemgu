"""Uygulama düzeyindeki değişiklikleri özgün Dalga 110 kaynaklarından ayrı ölç."""

from pathlib import Path
from tempfile import TemporaryDirectory
import argparse

from deney112 import RT, KOK, bagla, degistir, ir, nesne, oku
from dilsinama110_program import c_derle
from olcum112 import buyut, olc


def program(ad, kaynak):
    if ad == "ifade":
        # Yalnız rakam olduğu zaten kanıtlanan kısa öneki dilimlemeden hesapla.
        a = kaynak.index("    değişken baş = p.i;", kaynak.index("işlev sayı_oku"))
        b = kaynak.index("    değişken s = metin_kes", a)
        return kaynak[:a] + """    değişken baş = p.i;
    değişken x: tam64 = 0;
    iken p.i < p.n ve rakam(metin_bayt(p.s, p.i) olarak tam32) {
        değişken b = metin_bayt(p.s, p.i) olarak tam32;
        eğer p.i - baş < 9 { x = x * 10 + ((b - 48) olarak tam64); }
        p.i = p.i + 1;
    }
    eğer p.i > baş ve p.i - baş <= 9 { ver x; }
""" + kaynak[b:]
    if ad == "zamanlayici":
        a = kaynak.index("işlev puan(")
        b = kaynak.index("işlev seç(")
        s = kaynak[:a] + kaynak[b:]
        s = degistir(s, "    için kalan: d.kalan {", """    değişken puanlar = d.sıra;
    eğer metin_esit(kip, "SJF") { puanlar = j.süre; }
    eğer metin_esit(kip, "PRI") { puanlar = j.önem; }
    eğer metin_esit(kip, "EDF") { puanlar = j.sınır; }
    için kalan: d.kalan {""")
        return degistir(s, "puan(j, d, kip, i)", "puanlar[i]")
    raise ValueError(ad)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cpu", type=int, required=True)
    a = p.parse_args()
    for ad in ("ifade", "zamanlayici"):
        with TemporaryDirectory(dir="build") as td:
            d = Path(td)
            c_derle(d, "sure")
            g = d / "g"
            g.write_bytes(buyut(ad))
            rt = nesne(d, "rt", oku(RT))
            s = oku(KOK / (ad + ".kem"))
            olc(d, a.cpu, ad, {"K": bagla(d, "k", ir(d, s), rt),
                               "P": bagla(d, "p", ir(d, program(ad, s)), rt)}, g)
