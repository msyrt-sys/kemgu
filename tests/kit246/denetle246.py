"""Süreyi canlı eşik yapmadan ham kayıtları ve çalışan kodu birlikte doğrula."""
from decimal import Decimal
from pathlib import Path
import time

import eslik246
import sinama246
from denetle import denetle
from olcum import BOYLAR, lig, yuk
from sinama import Fark, kirmizi

BELGE = Path("docs/drivers")
YOLLAR = {"json.tam_oku", "json.tam_yaz", "json.kesir_oku", "json.kesir_yaz",
          "tablo.kur", "tablo.buyut", "tablo.zincir", "metin.kod_noktalari", "metin.karma"}


def siralama(metin):
    once = lig.oku(BELGE / "codex237_lig.tsv")
    denetle(once)
    kalan = {(ad, n): oran for ad, n, _, _, _, oran, _ in
             (s.split("\t") for s in once.splitlines()[1:]) if Decimal(oran) < 103}
    sira = []
    for satir in metin.splitlines()[1:]:
        koken, ad, n, oran, c, kem = satir.split("\t")
        if kalan.pop((ad, n), None) != oran or not (koken and c and kem):
            raise Fark("köken", satir)
        sira.append((koken, Decimal(oran)))
    if kalan or len(sira) != 35 or sira != sorted(sira):
        raise Fark("köken")


def olcum(metin):
    try:
        denetle(metin)
    except (KeyError, ValueError) as hata:
        raise Fark("ölçüm") from hata
    kazanc = set()
    for satir in metin.splitlines()[1:]:
        ad, n, _, e, y, _, _ = satir.split("\t")
        eski, yeni = Decimal(e), Decimal(y)
        if 100*eski >= 103*yeni:
            kazanc.add(ad)
        if int(n) == yuk(ad, BOYLAR[0]) and 100*yeni > 103*eski:
            raise Fark("küçük", ad)
    if YOLLAR - kazanc:
        raise Fark("kazanç", YOLLAR - kazanc)


def kayit():
    ozet = lig.oku(BELGE / "codex246_sira.tsv")
    siralama(ozet)
    kirmizi("köken", siralama, ozet.rsplit("\n", 2)[0])
    veri = lig.oku(BELGE / "codex246_lig.tsv")
    olcum(veri)
    kirmizi("ölçüm", olcum, veri.rsplit("\n", 2)[0])
    # Tutarlı oranlarla tam sınırı kabul et, bir puan fazlasını reddet.
    kisa = next(s for s in veri.splitlines() if s.startswith("metin.karma\t64\t"))
    olcum(veri.replace(kisa, "metin.karma\t64\t103\t100\t103\t100.00\t0.971"))
    kirmizi("küçük", olcum, veri.replace(kisa, "metin.karma\t64\t104\t100\t104\t100.00\t0.962"))
    for s in veri.splitlines():
        if s.startswith("tablo.kur\t"):
            ad, n = s.split("\t")[:2]
            veri = veri.replace(s, f"{ad}\t{n}\t100\t102\t100\t100.00\t1.020")
    kirmizi("kazanç", olcum, veri)


if __name__ == "__main__":
    bas = time.monotonic()
    kayit()
    eslik246.calistir()
    sinama246.calistir()
    print("KIT246 OK 35 köken, 90 ölçüm, 3 × 100128 tur, 4 kayıt ve",
          1 + sum(len(x[2]) for x in sinama246.GRUP.values()), "kaynak bozması,",
          round(time.monotonic() - bas, 2), "sn")
