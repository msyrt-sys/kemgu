"""Kaynakları yalnız geçici dizinde değiştir. Derleme hatası bozma sayılmaz."""
from itertools import permutations
from pathlib import Path
import tempfile

from gunluk import KOK, Fark, calistir, oku, vakalar

# Her programın gerçek işini bozan bir değişiklik.
BOZ = {
    "paket": ("obeb_dizi", "ekok_dizi"),
    "ortalama": ("ist_ortalama", "ist_aralik"),
    "sik": ("ist_en_sik", "ist_aralik"),
    "ortanca": ("ist_medyan", "ist_aralik"),
    "aciklik": ("dizi_aralik", "dizi_toplam"),
    "cesit": ("benzersiz(d)", "d"),
    "esik": ("60)", "61)"),
    "periyot": ("ekok_dizi", "obeb_dizi"),
    "oran": ("k[1]", "k[0]"),
    "paylar": ("denk_mi(a, b)", "a[0] == b[0]"),
    "hafta": ("haftanin_gunu", "yilin_gunu"),
    "yilgun": ("yilin_gunu", "haftanin_gunu"),
    "mola": ("n + 15", "n - 15"),
    "hazirlik": ("n - 30", "n + 30"),
    "etiket": ("t, 6", "t, 5"),
    "uzanti": ("son_indeks", "indeks"),
    "ayna": ("yansit(s)", "s"),
    "uzunluk": ("karakter_sayisi(s)", "metin_uzunluk(s)"),
    "alan": ('s, ";"', 's, ","'),
    "liste": ('" · "', '","'),
}


def degistir(kod, eski, yeni):
    # İçe aktarma ile çağrıyı birlikte değiştir.
    if kod.count(eski) != 1 + sum(eski in s for s in kod.splitlines() if s.startswith("kullan ")):
        raise ValueError(f"Bozma yeri değişti {eski}")
    return kod.replace(eski, yeni)


def denetle():
    ortak = oku(KOK / "ortak.kem")
    deneyler = dict(vakalar())
    if BOZ.keys() != deneyler.keys():
        raise ValueError("Program başına bir bozma bekleniyor")
    olculer = {"ortanca": "ist_medyan", "ortalama": "ist_ortalama", "sik": "ist_en_sik"}
    karisim = [(ad, (olculer[ad], olculer[diger])) for ad, diger in permutations(olculer, 2)]
    for ad, cift in [*BOZ.items(), *karisim]:
        kod = degistir(oku(KOK / (ad + ".kem")), *cift)
        with tempfile.TemporaryDirectory(dir="build", prefix="boz266-") as td:
            try:
                calistir(Path(td), ad, ortak, deneyler[ad], kod)
            except Fark as hata:
                print("KIRMIZI", hata)
            else:
                raise AssertionError(f"Sessiz bozma {ad}")


if __name__ == "__main__":
    denetle()
