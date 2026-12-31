"""Kısa ve tam koşumun ortak kayıt denetimi."""

import argparse
import csv
import re
import sys
import time

from ek import ek_havuz
from model import VERI, matris
from rapor import beklenti, gozlem, rapor
from uret import program


def aciklar():
    kayit = {}
    with (VERI / "acik.tsv").open(encoding="utf-8", newline="") as f:
        tablo = csv.reader(f, delimiter="\t")
        if next(tablo, None) != "bulgu birleşim kip sınıf beklenen gelen".split():
            raise ValueError("açık tablosu başlığı bozuk")
        for no, ad, kip, sinif, bek, gelen in tablo:
            if not re.fullmatch(r"C16[35]-\d{3}", no) or (ad, kip) in kayit:
                raise ValueError(f"bozuk veya yinelenen açık satırı: {ad} {kip}")
            kayit[ad, kip] = (sinif, bek, gelen)
    return kayit


def denetle(sonuclar, kayit):
    bulunan = {(d.ad, k): (s, beklenti(d), g) for d, k, s, g in sonuclar
               if s not in {"doğru", "ret"}}
    hatalar = []
    for anahtar, sonuc in bulunan.items():
        if kayit.get(anahtar) != sonuc:
            s, bek, gelen = sonuc
            hatalar.append(f"yeni sapma {anahtar} {s}, beklenen {bek!r}, gelen {gelen!r}")
    for anahtar in sorted(kayit.keys() - bulunan.keys()):
        hatalar.append(f"bayat açık satırı {anahtar}")
    if hatalar:
        raise ValueError("\n".join(hatalar))


def main():
    basla = time.monotonic()
    p = argparse.ArgumentParser(description=__doc__)
    secim = p.add_mutually_exclusive_group()
    secim.add_argument("--tam", action="store_true", help="tüm belirli birleşimleri ölç")
    secim.add_argument("--gozlem", action="store_true", help="belirsizleri hüküm vermeden gözle")
    secim.add_argument("--kaynak", help="tek bir yer/tip/işlem için kaynak yazdır")
    a = p.parse_args()
    durumlar = matris()
    if a.gozlem:
        gozlem(durumlar)
        return
    if a.kaynak:
        for d in [*durumlar, *ek_havuz(durumlar)]:
            if d.ad == a.kaynak:
                print(program([d]), end="")
                return
        raise ValueError("bilinmeyen birleşim")
    if a.tam:
        durumlar.extend(ek_havuz(durumlar.copy()))
    kayit = aciklar()
    sonuclar = rapor(durumlar, a.tam)
    denetle(sonuclar, kayit)
    sure = time.monotonic() - basla
    if not a.tam and sure >= 90:
        raise ValueError(f"kısa matris süre sınırı: {sure:.2f} sn")
    print(f"MATRIS163 OK · {len(sonuclar)} ölçüm · {len(kayit)} açık kip kaydı · {sure:.2f} sn")


if __name__ == "__main__":
    try:
        main()
    except ValueError as hata:
        sys.exit(str(hata))
