"""Yirmi işlev, üç boy. Süre oynayabilir, yürütülen LLVM komutu sınırlı."""
import csv
from pathlib import Path
import platform
import tempfile
from time import monotonic

import boz
from model import BOYLAR, ISLER, ornek
from olc import KOK, dene, derle, hazirla, kos, CC
from sinir import sinir


class Asim(ValueError):
    pass


def tavanlar():
    # Komut sayısı makineye bağlı. İki tablo da kendi makinesinde ölçüldü.
    ad = "tavan_x86_64.tsv" if platform.machine() == "x86_64" else "tavan.tsv"
    with (KOK/ad).open(encoding="utf-8", newline="") as f:
        satirlar = list(csv.reader(f, delimiter="\t"))
    if (len(ISLER) != 20 or len(set(ISLER)) != 20 or len(BOYLAR) != 3
            or [r[0] for r in satirlar[1:]] != ISLER or any(len(r) != 4 for r in satirlar)):
        raise ValueError("20 işlev × 3 boy gerekiyor")
    return {ad: list(map(int, sayilar)) for ad, *sayilar in satirlar[1:]}


def denetle(ad, adet, tavan):
    if not 0 < adet <= tavan:
        raise Asim((ad, adet, tavan))


def kapi(d):
    tavan = tavanlar()
    hazirla(d, False)
    k = derle(d, "K", False)["say"]
    c = derle(d, "C", False)["say"]
    # Eşliğin sayaç eklenmemiş, gerçek çalışma zamanı ile de sağlandığını doğrula.
    yerli = d/"yerli"
    kos(*CC, "-O3", d/"K.ll", d/"kos.o", "build/kdl_runtime.o", "-lm", "-o", yerli)
    for ad in ISLER:
        for j, n in enumerate(BOYLAR):
            x, p = ornek(ad, n)
            dene(c, ad, x, p)
            dene(yerli, ad, x, p)
            denetle(ad, dene(k, ad, x, p)[0], tavan[ad][j])
    sinir(yerli)
    boz.eslik(d)
    boz.json_boy(d)
    boz.uzayan(d)
    yavas = boz.agir(d)
    # Karma boşluk kazanımı düz boşluk taramasını pahalılaştırmamalı.
    # Taban 15517 ve 15519 komut. Tavan = taban * 103 // 100.
    for ad, x, p, ust in [
        ("pozisyonlar", *ornek("pozisyonlar", BOYLAR[-1]), tavan["pozisyonlar"][-1]),
        ("kirp_sol", " "*16384+"x", "", 15517*103//100),
        ("kirp_sag", "x"+" "*16384, "", 15519*103//100),
    ]:
        denetle(ad, dene(k, ad, x, p)[0], ust)
        adet = dene(yavas, ad, x, p)[0]
        try:
            denetle(ad, adet, ust)
        except Asim as hata:
            print("KIRMIZI aynı çıktı, komut tavanı", hata)
        else:
            raise ValueError(("Yavaş kol tavanı aşmadı", ad))


if __name__ == "__main__":
    bas = monotonic()
    with tempfile.TemporaryDirectory(dir="build", prefix="kithiz286-") as td:
        kapi(Path(td))
    print(f"KITHIZ286 OK 20 × 3, {monotonic()-bas:.2f} sn")
