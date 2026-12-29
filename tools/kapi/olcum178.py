"""Dalga 178 öncesi seçimi aynı dosya evreninde yeniden ölç. Kapı çalıştırmaz."""

import argparse
import csv
from collections import Counter
from pathlib import Path

from kapi_haritasi import KOK, tutan_desenler
from kapi_secici import TAM, git, kurallari_oku, yollar


def taban_oku(taban):
    ref = git(KOK, "rev-parse", "--verify", "--end-of-options",
              taban + "^{commit}").decode("ascii").strip()
    dosyalar = yollar(git(KOK, "ls-tree", "-rz", "--name-only", ref))
    parcalar = sorted(y for y in dosyalar if y.startswith("test/kapi_haritasi.d/")
                      and y.endswith(".tsv"))
    parcalar.append("tools/kapi/surucu_kapilari.tsv")
    metin = "\n".join(git(KOK, "show", f"{ref}:{y}").decode("utf-8") for y in parcalar)
    return dosyalar, kurallari_oku(metin)


def eski(kurallar, tutan):
    # Yalnız karşılaştırmada kullanılan eski öncelik. + tek başına kısa seçim yapmaz.
    ilk = next((d for d in tutan if not d.startswith("+")), None)
    kullanilan = [d for d in tutan if d == ilk or d.startswith("+")]
    kapilar = set().union(*(kurallar[d] for d in kullanilan))
    return kullanilan, TAM if ilk is None or "test_tumu" in kapilar else kapilar


def liste(adlar):
    return " ".join(sorted(adlar))


def yaz(yol, baslik, satirlar):
    with yol.open("w", encoding="utf-8", newline="") as f:
        tablo = csv.writer(f, delimiter="\t", lineterminator="\n")
        tablo.writerow(baslik.split())
        tablo.writerows(satirlar)


def tabani_olc(dizin, dosyalar, kurallar):
    gorulen, secilen = Counter(), Counter()
    kayit = {}
    for yol in dosyalar:
        tutan = list(tutan_desenler(kurallar, yol))
        kullanilan, kapilar = eski(kurallar, tutan)
        gorulen.update(tutan)
        secilen.update(kullanilan)
        kayit[yol] = kapilar
    olu = [(d, gorulen[d], liste(k)) for d, k in kurallar.items() if not secilen[d]]
    yaz(dizin / "eski.tsv", "yol kapilar", ((y, liste(k)) for y, k in kayit.items()))
    yaz(dizin / "olu.tsv", "desen dosya kapilar", olu)
    print(f"{len(dosyalar)} dosya, {len(kurallar)} satır, {len(olu)} ölü "
          f"({len(gorulen) - len(secilen)} gölgede, {len(kurallar) - len(gorulen)} yolsuz)")
    return kayit


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--taban", required=True, help="Eski haritanın çift kaydı giderilmiş sürümü")
    p.add_argument("--dizin", type=Path, default=KOK / "build/kapi178")
    a = p.parse_args()
    a.dizin.mkdir(parents=True, exist_ok=True)
    dosyalar, kurallar = taban_oku(a.taban)
    tabani_olc(a.dizin, dosyalar, kurallar)


if __name__ == "__main__":
    main()
