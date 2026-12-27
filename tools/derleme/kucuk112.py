"""H0/H4 için tek işi öne çıkaran eş programlar."""

from deney112 import EK, EKLER, KOK, bagla, ir, kos, oku

BOY = {"akis": (250000000, 4), "dizi": (10000000, 900), "birlesim": (900000000, 1),
       "sozluk": (75000, 1), "sirala": (60000000, 1)}


def kucuk(d, ad, rt, g, uzun):
    n, tur = BOY[ad] if uzun else (257, 2)
    if ad == "akis":
        parca = bytes(range(256)) * 1024
        with g.open("wb") as f:
            for i in range(0, n, len(parca)):
                f.write(parca[:n-i])
    else:
        g.touch()
    bolum = oku(EKLER / "is112.kem.in").split("// --- ")
    kod = dict(s.split("\n", 1) for s in bolum[1:])[ad]
    ithal = {"akis": "kullan stdlib::dosya::{handle_gecerli_mi};", "sozluk": "kullan stdlib::eslem::{eslem_koy, eslem_bul_ya_da};",
             "sirala": "kullan stdlib::sirali::{hizli_sirala};"}.get(ad, "")
    ll = ir(d, bolum[0].replace("@ithal", ithal).replace("@is", kod))
    if ad == "birlesim" and "call ptr @kdl_metin_biriktir" not in ll:
        raise ValueError("Birikimli ekleme üretilmedi")
    c = d / ("c" + EK)
    c2 = d / ("c2" + EK)
    cc = ["clang", "-O2", "-fwrapv", "-D"+ad, "-I", KOK, EKLER / "is112.c"]
    kos([*cc, "-o", c])
    kos([*cc, "-fsanitize=bounds,object-size", "-fsanitize-trap=all", "-o", c2])
    return {"C": c, "K": bagla(d, "temel", ll, rt), "C2": c2}, (str(n), str(tur))
