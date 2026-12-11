"""Ölçümlü takım raporuna sınıf, kip ve iş verimi ekler."""
import argparse
from collections import defaultdict
import math
import os
from pathlib import Path
import re
import sys

KOK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KOK / "test"))
from zaman_raporu import Olcum, bicim, butceleri_oku, raporla


def oku(yol):
    sonuc = Olcum()
    siniflar = {}
    with yol.open(encoding="utf-8") as girdi:
        for no, satir in enumerate(girdi, 1):
            if not satir.strip():
                continue
            try:
                ad, bas, son, kod, sinif = satir.rstrip("\r\n").split("\t")
                bas, son, kod = float(bas), float(son), int(kod)
                if not ad or not math.isfinite(bas) or not math.isfinite(son) or son < bas:
                    raise ValueError("geçersiz hedef veya süre")
                if sinif not in {"x86-qemu", "arm-qemu", "derleyici", "diger"}:
                    raise ValueError("geçersiz kapı sınıfı")
                if siniflar.setdefault(ad, sinif) != sinif:
                    raise ValueError("aynı kapı birden fazla sınıfta")
            except ValueError as hata:
                raise ValueError(f"{yol}:{no}: bozuk zaman kaydı ({hata})") from hata
            sonuc.sureler[ad] = sonuc.sureler.get(ad, 0.0) + (son - bas)
            sonuc.baslangic = min(sonuc.baslangic, bas)
            sonuc.bitis = max(sonuc.bitis, son)
            if kod:
                sonuc.hatalar.add(ad)
    return sonuc, siniflar


def goster(kayit, siniflar, butceler, build, adet, kip, duvar, is_sayisi):
    print(f"Takım kipi: {kip}")
    if duvar is not None and kayit.sureler:
        kayit.bitis = kayit.baslangic + duvar
    siki = os.environ.get("ZAMAN_BUTCE_SIKI") == "1"
    kod = raporla(kayit, butceler, build, adet, siki)
    kapilar = {ad: sure for ad, sure in kayit.sureler.items() if ad.startswith("calistir_")}
    toplamlar = defaultdict(float)
    for ad, sure in kapilar.items():
        toplamlar[siniflar[ad]] += sure
    print("  Sınıf toplamları: " + " · ".join(f"{s} {bicim(toplamlar[s])}" for s in
                                              ("x86-qemu", "arm-qemu", "derleyici", "diger")))
    if kapilar:
        ad, sure = max(kapilar.items(), key=lambda p: p[1])
        print(f"  Kritik yol (en uzun kapı): {ad} {bicim(sure)}")
    duvar = kayit.duvar if duvar is None else duvar
    if duvar:
        verim = 100 * sum(kapilar.values()) / (duvar * is_sayisi)
        print(f"  Paralellik verimi: %{verim:.1f} · {is_sayisi} make işi")
    return kod


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("zaman", type=Path)
    p.add_argument("build", type=Path)
    p.add_argument("adet", type=int, nargs="?", default=15)
    p.add_argument("--butce", type=Path, default=KOK / "test/kapi_butce.tsv")
    p.add_argument("--kip", choices=("yerel", "bölünmüş"), default="yerel")
    p.add_argument("--duvar", type=float)
    p.add_argument("--is", dest="is_sayisi", type=int)
    a = p.parse_args()
    if a.duvar is not None and (not math.isfinite(a.duvar) or a.duvar <= 0):
        p.error("duvar süresi pozitif olmalı")
    if a.is_sayisi is None:
        j = re.search(r"(?:^|\s)-j\s*(\d+)\b", os.environ.get("MAKEFLAGS", ""))
        a.is_sayisi = int(j[1]) if j else 1
    if a.is_sayisi < 1:
        p.error("iş sayısı pozitif olmalı")
    try:
        kayit, siniflar = oku(a.zaman)
        return goster(kayit, siniflar, butceleri_oku(a.butce), a.build, a.adet, a.kip, a.duvar, a.is_sayisi)
    except (OSError, ValueError) as hata:
        p.exit(2, f"Zaman raporu üretilemedi: {hata}\n")


if __name__ == "__main__":
    sys.exit(main())
