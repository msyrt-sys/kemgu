"""İki nokta tablosunda ad değişikliklerini ve koruma kayıplarını ayır."""
import argparse
import csv
from pathlib import Path

BASLIK = "nokta\tkod\tişlev\tsıra\ttür\tdosya\tilk_test\tsınıf"


def oku(metin):
    satirlar = csv.reader(metin.splitlines(), delimiter="\t", quoting=csv.QUOTE_NONE)
    if next(satirlar, []) != BASLIK.split("\t"):
        raise ValueError("Nokta tablosu başlığı geçersiz")
    tablo = {}
    for no, kod, ad, sira, tur, _, _, sinif in satirlar:
        # Aynı işlev içinde aynı tanıyı veren bağımsız dalları ezme.
        anahtar = (kod, ad, tur, int(sira))
        if anahtar in tablo:
            raise ValueError(f"Yinelenen nokta {anahtar}")
        tablo[anahtar] = (no, sinif)
    return tablo


def fark(eski, yeni):
    kalan = oku(yeni)
    kayip, adlar, silinen = [], [], []
    for (kod, ad, tur, i), (no, once) in sorted(oku(eski).items()):
        anahtar = kod, ad, tur, i
        # Dış sarmalayıcıya taşınan derinlik denetimlerini eşleme.
        ic = kod, ad + "_ic", tur, i
        if anahtar not in kalan and ic in kalan:
            adlar.append(f"{kod} {ad} → {ic[1]} #{i} ({tur})")
            anahtar = ic
        if anahtar not in kalan:
            silinen.append(f"{kod} {ad} #{i} ({tur}, {no}, {once})")
            continue
        numara, sonra = kalan.pop(anahtar)
        if once == "yakalandı" and sonra != once:
            kayip.append(f"{kod} {anahtar[1]} #{i} ({tur}, {numara}) {once} → {sonra}")
    for baslik, liste in (("Koruma kaybı", kayip), ("İşlev adı değişti", adlar),
                          ("Eski noktaya eş bulunamadı", silinen),
                          ("Yeni nokta", [f"{k} {a} #{i} ({t}, {n}, {s})"
                                          for (k, a, t, i), (n, s) in sorted(kalan.items())])):
        if liste:
            yield f"{baslik} ({len(liste)})"
            yield from ("  " + satir for satir in liste)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("eski", type=Path)
    ap.add_argument("yeni", type=Path)
    a = ap.parse_args()
    print(*fark(a.eski.read_text(encoding="utf-8"), a.yeni.read_text(encoding="utf-8")), sep="\n")
