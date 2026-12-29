"""Ölçülen ve tanımı açık olmayan satırları ayrı tablolarda sakla."""

import csv
import tempfile
from collections import Counter
from pathlib import Path

from kos import KIPLER, olc, secili
from uret import beklenen


def beklenti(d):
    if d.tani:
        return d.tani
    n = beklenen(d)
    return f"{n} {n}"


def yaz(yol, baslik, satirlar):
    with yol.open("w", encoding="utf-8", newline="") as f:
        tablo = csv.writer(f, delimiter="\t", lineterminator="\n")
        tablo.writerow(baslik.split())
        tablo.writerows(satirlar)


def rapor(durumlar, tam):
    klasor = Path(tempfile.mkdtemp(prefix="sonuc163-", dir="build"))
    print("Rapor", klasor, flush=True)
    plan = {(d.ad, kip) for n, d in enumerate(durumlar)
            if d.sinif != "belirsiz" and (tam or secili(d, n))
            for kip in (("--check",) if d.tani else KIPLER)}
    yaz(klasor / "belirsiz.tsv", "birleşim kurallar neden",
        ((d.ad, d.kurallar, d.neden) for d in durumlar if d.sinif == "belirsiz"))
    sonuclar = list(olc(durumlar, tam))
    if not sonuclar:
        raise ValueError("sıfır birleşim")
    if plan != {(d.ad, k) for d, k, _, _ in sonuclar} or len(sonuclar) != len(plan):
        raise ValueError("eksik veya yinelenen ölçüm")
    yaz(klasor / "gecerli.tsv", "birleşim kurallar kip beklenen gelen sınıf",
        ((d.ad, d.kurallar, k, beklenti(d), g, s)
         for d, k, s, g in sonuclar if not d.tani))
    yaz(klasor / "gecersiz.tsv", "birleşim kurallar neden beklenen gelen ret aile sınıf",
        ((d.ad, d.kurallar, d.neden, d.tani, g,
          "evet" if s in {"ret", "farklı tanı"} else "hayır" if s == "haksız kabul" else "?",
          "evet" if s == "ret" else "hayır", s)
         for d, _, s, g in sonuclar if d.tani))
    print("Tanım", dict(Counter(d.sinif for d in durumlar if not d.ek)))
    print("Ek havuz", sum(d.ek for d in durumlar))
    print("Ölçüm", dict(Counter((k, s) for _, k, s, _ in sonuclar)))
    return sonuclar
