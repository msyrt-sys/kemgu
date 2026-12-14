"""İki Spark ölçüm kaydının aynı, ardışık ve başarılı koşumları gösterdiğini denetle."""

import argparse
import csv
from datetime import datetime
from pathlib import Path


def oku(taban, ad):
    return taban.with_suffix(f".{ad}").read_text(encoding="utf-8").strip()


def kayit(taban):
    if oku(taban, "rc") != "0":
        raise ValueError(f"{taban.name} sıfırla tamamlanmadı")
    rapor = oku(taban, "zaman_raporu.txt")
    if "Takım kipi: yerel" not in rapor:
        raise ValueError(f"{taban.name} Spark yerel koşumu olarak kaydedilmedi")
    with taban.with_suffix(".kapilar.tsv").open(encoding="utf-8", newline="") as f:
        durumlar = [satir["kod"] for satir in csv.DictReader(f, delimiter="\t")]
    if "hata" in durumlar or not durumlar.count("0"):
        raise ValueError(f"{taban.name} kapı tablosu yeşil değil")
    bas, son = (datetime.fromisoformat(oku(taban, ad)) for ad in ("baslangic", "bitis"))
    if bas >= son:
        raise ValueError(f"{taban.name} başlangıç ve bitiş sırası geçersiz")
    return bas, son, oku(taban, "commit"), durumlar.count("0")


def tam_takim(ilk, ikinci):
    if ilk.resolve() == ikinci.resolve():
        raise ValueError("Aynı Spark kaydı iki kez kullanılmış")
    a, b = kayit(ilk), kayit(ikinci)
    if a[1] > b[0]:
        raise ValueError("Spark koşumları örtüşüyor veya ters sırada")
    if a[2] != b[2]:
        raise ValueError("Spark koşumlarının derlediği commit farklı")
    print(f"Spark ardışık tam takım {a[3]} ve {b[3]} yeşil kapı, commit {a[2][:8]}")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("ilk", type=Path)
    p.add_argument("ikinci", type=Path)
    a = p.parse_args()
    try:
        tam_takim(a.ilk, a.ikinci)
    except (OSError, ValueError) as hata:
        raise SystemExit(str(hata))
