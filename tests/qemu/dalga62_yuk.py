"""Okuyucu ailelerini iki TCG yük konuğuyla ölç ve başarı satırlarını say."""
import argparse
from pathlib import Path

from dalga58_yuk import KAPILAR, tam, tara
from dalga60_yuk import OKUYUCU
from dalga61_yuk import T3

GRUPLAR = {
    "dalga62-duzen": ("tablo", "kat", "liste", "kod", "gorunum"),
    "dalga62-etkilesim": ("secim", "kayit", "hedef", "olcek", "sade"),
    "dalga62-belge": ("ayrinti", "gecmis", "yuzer", "onar", "kodlama", "yon", "odak"),
}
ORNEKLER = ["buyuk", *(ad for grup in GRUPLAR.values() for ad in grup)]
T4 = {
    "dalga62-konak": [
        *((rf"CHATGPT_DOGRULA OK tests/drivers/uygulama/t4_{ad}_test[.]kem$", 1)
          for ad in ORNEKLER),
        ("T4 sınır tablosu OK [0-9]+$", 1),
        ("KILAVUZ INDEKS OK [0-9]+ konu$", 1),
        *((f"{d} T4 [0-9]+ deneme sıfır tavan OK$", 1) for d in ("kemgu", "codegen")),
    ],
    "dalga62-olcum": [(f"{d} {ad} [0-9.]+ ms [0-9]+ KiB$", 1)
                      for d in ("kemgu", "codegen") for ad in ("ayrıştırma", "yerleşim", "çizim")],
}
for grup, kipler in GRUPLAR.items():
    T4[grup] = [(f"T4 QEMU build/{d} {ad} OK$", 1)
                for ad in kipler for d in ("kemgu", "codegen")]
KAPILAR.update(T3)
KAPILAR.update(OKUYUCU)
KAPILAR.update(T4)


def denetle(yol):
    metin = yol.read_text(encoding="utf-8", errors="replace")
    eksik = [ad for ad in T4 if not tam(ad, metin)]
    if eksik:
        raise ValueError(f"Eksik, atlanan veya yinelenen T4 sonuçları {eksik}")
    print("T4 günlük denetimi geçti", len(T4))


if __name__ == "__main__":
    onceki = [*T3, *OKUYUCU, "dalga59-html", "dalga59-css", "dalga59-ek"]
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--denetle", type=Path)
    p.add_argument("--kapi", action="append", choices=[*T4, *onceki])
    a = p.parse_args()
    if a.denetle:
        denetle(a.denetle)
    else:
        raise SystemExit(tara(a.kapi or [*T4, *onceki]))
