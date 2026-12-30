"""Kayıtlı sürelerin sınırlarını ve çalışan kitaplığın eşliğini denetle."""
from decimal import Decimal
from pathlib import Path
import sys
import time

from sinama import Fark, GRUP, calistir, kirmizi, lig
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lig215"))
from denetle import denetle
from olcum import BOYLAR, yuk


def sira(tablo):
    once = lig.oku("docs/drivers/codex232_lig.tsv")
    denetle(once)
    veri = [s.split("\t") for s in once.splitlines()[1:]]
    kalan = sorted((x for x in veri if Decimal(x[5]) < 103), key=lambda x: Decimal(x[5]))
    satirlar = tablo.splitlines()[1:]
    if len(kalan) != 37 or len(satirlar) != len(kalan):
        raise Fark("sıralama")
    for i, (x, s) in enumerate(zip(kalan, satirlar), 1):
        y = s.split("\t")
        if len(y) != 6 or y[:4] != [str(i), x[0], x[1], x[5]] or not all(y[4:]):
            raise Fark("sıralama", s)


def sinir(tablo):
    try:
        denetle(tablo)
    except (KeyError, ValueError) as hata:
        raise Fark("ölçüm") from hata
    kazanan = set()
    for s in tablo.splitlines()[1:]:
        ad, n, _, e, y, _, _ = s.split("\t")
        once, son = Decimal(e), Decimal(y)
        if int(n) == yuk(ad, BOYLAR[0]) and 100*son > 103*once:
            raise Fark("kısa", ad)
        if 100*once >= 103*son:
            kazanan.add(ad)
    # Her değişen yolda üç boydan en az birinde ölçülebilir kazanç.
    gerekli = {"dizi.benzersiz", "tablo.kur", "tablo.buyut", "metin.uzun", "metin.sirala",
               "metin.birlestir_liste", "json.tam_oku", "json.kesir_oku", "regex.ara"}
    if gerekli - kazanan:
        raise Fark("kazanç", gerekli - kazanan)


def kayitlar():
    ozet = lig.oku("docs/drivers/codex237_sira.tsv")
    sira(ozet)
    kirmizi("sıralama", sira, ozet.rsplit("\n", 2)[0])
    denetle(lig.oku("docs/drivers/codex237_ilk.tsv"))
    veri = lig.oku("docs/drivers/codex237_lig.tsv")
    sinir(veri)
    kirmizi("ölçüm", sinir, veri.rsplit("\n", 2)[0])
    # Ham sürelerden tam %3 kabulü, %4 reddi. Oranlar da tutarlı kalır.
    ornek = next(s for s in veri.splitlines() if s.startswith("metin.karma\t64\t"))
    sinir(veri.replace(ornek, "metin.karma\t64\t103\t100\t103\t100.00\t0.971"))
    kirmizi("kısa", sinir, veri.replace(ornek, "metin.karma\t64\t104\t100\t104\t100.00\t0.962"))
    for s in veri.splitlines():
        if s.startswith("tablo.kur\t"):
            ad, n = s.split("\t")[:2]
            veri = veri.replace(s, f"{ad}\t{n}\t100\t102\t100\t100.00\t1.020")
    kirmizi("kazanç", sinir, veri)


if __name__ == "__main__":
    bas = time.monotonic()
    kayitlar()
    calistir()
    print("KIT237 OK 37 neden, 90 ölçüm, 4 kayıt ve",
          sum(len(x[1]) for x in GRUP.values()), "kaynak bozması,",
          round(time.monotonic() - bas, 2), "sn")
