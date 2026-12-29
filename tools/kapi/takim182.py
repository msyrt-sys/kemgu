"""Ölçümlü make dökümünü oku. Zaman birimi saniyedir."""
import argparse
from dataclasses import dataclass
from math import isfinite
from pathlib import Path


@dataclass(frozen=True)
class Kayit:
    ad: str
    bas: float
    son: float
    kod: int

    @property
    def sure(self):
        return self.son - self.bas


def oku(yol):
    kayitlar = []
    for no, satir in enumerate(yol.read_text(encoding="utf-8").splitlines(), 1):
        # Koşucunun dosya listesini yalnız ilk ölçümden önce kabul et.
        if not satir or ("\t" not in satir and not kayitlar and
                         satir.startswith(("/", "-rw"))):
            continue
        try:
            ad, bas, son, kod, *ek = satir.split("\t")
            k = Kayit(ad, float(bas), float(son), int(kod))
            if (not ad or not all(map(isfinite, (k.bas, k.son))) or k.bas > k.son
                    or not 0 <= k.kod <= 255 or len(ek) > 1):
                raise ValueError
        except ValueError as hata:
            raise ValueError(f"{yol}:{no} geçersiz zaman kaydı") from hata
        kayitlar.append(k)
    if not kayitlar:
        raise ValueError("Zaman kaydı yok")
    return kayitlar


def en_uzun(kayitlar, adet=40):
    # Bir kapının birden çok tarif satırı olabilir. Tek satırın süresine
    # göre sırala, aynı kapıyı iki kez seçme.
    sirali = sorted(kayitlar, key=lambda k: k.sure, reverse=True)
    tek = {}
    for k in sirali:
        tek.setdefault(k.ad, k)
    return list(tek.values())[:adet]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("dokum", type=Path)
    a = p.parse_args()
    kayitlar = oku(a.dokum)
    print(f"{len(kayitlar)} kayıt, {sum(k.kod != 0 for k in kayitlar)} başarısız, "
          f"duvar {max(k.son for k in kayitlar)-min(k.bas for k in kayitlar):.2f} sn")
    for k in en_uzun(kayitlar):
        print(f"{k.ad}\t{k.sure:.3f}\t{k.kod}")


if __name__ == "__main__":
    main()
