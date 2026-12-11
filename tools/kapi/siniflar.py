"""Tam takım kapılarının Makefile sınıflarını ve kapsamını doğrular."""
import argparse
from collections import Counter
from pathlib import Path
import re

from make_tarifleri import tarifleri_oku

SINIFLAR = ("x86-qemu", "arm-qemu", "derleyici", "diger")
KOK = Path(__file__).resolve().parents[2]
# Tarif içindeki doğrudan alt-make çağrılarının görünen test hedefleri.
ALT_MAKE = re.compile(r"\$\(MAKE\)\s+(calistir_\w+)")


def agac(tarifler, hedefler):
    ziyaret = set()
    bekleyen = list(hedefler)
    while bekleyen:
        ad = bekleyen.pop()
        if ad in ziyaret:
            continue
        ziyaret.add(ad)
        if ad in tarifler:
            tarif = tarifler[ad]
            bekleyen.extend(tarif.onkosullar)
            bekleyen.extend(ALT_MAKE.findall(tarif.komut))
    return {ad for ad in ziyaret if ad.startswith("calistir_")}


def dogrula(tarifler):
    tumu = agac(tarifler, ("test_tumu",))
    siniflar = {}
    for sinif in SINIFLAR:
        for ad in tarifler["kapi_sinifi_" + sinif].onkosullar:
            if ad in siniflar:
                raise ValueError(f"kapı birden fazla sınıfta: {ad}")
            siniflar[ad] = sinif
    eksik, fazla = tumu - siniflar.keys(), siniflar.keys() - tumu
    if eksik or fazla:
        raise ValueError(f"eksik sınıflar: {sorted(eksik)}; takım dışı: {sorted(fazla)}")
    return siniflar


def zaman_sinifla(yol, siniflar):
    satirlar = yol.read_text(encoding="utf-8").splitlines()
    gecici = yol.with_suffix(".yeni.tsv")
    with gecici.open("w", encoding="utf-8") as f:
        for satir in satirlar:
            ad = satir.split("\t", 1)[0]
            f.write(f"{satir}\t{siniflar.get(ad, 'diger')}\n")
    gecici.replace(yol)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--zaman", type=Path)
    p.add_argument("--makefile", default="Makefile")
    a = p.parse_args()
    try:
        siniflar = dogrula(tarifleri_oku(KOK, a.makefile))
        if a.zaman:
            zaman_sinifla(a.zaman, siniflar)
        say = Counter(siniflar.values())
        print(f"KAPI SINIFLARI {len(siniflar)}: " + " ".join(f"{s}={say[s]}" for s in SINIFLAR))
    except (KeyError, OSError, ValueError) as hata:
        p.exit(1, f"KAPI SINIFLARI KIRMIZI: {hata}\n")


if __name__ == "__main__":
    main()
