"""Aynı kapı kümesinin iki zaman kaydını karşılaştır. En çok uzayan kapı önce gelir."""
import argparse
import csv
from pathlib import Path
import sys

KOK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KOK / "test"))
from zaman_raporu import butceleri_oku, kayitlari_oku


def oku(yol):
    # Bağımsız hedef dört, ölçümlü takım sınıf eklenmiş beş sütun yazar.
    with yol.open(encoding="utf-8") as f:
        ilk = next((s for s in f if s.strip()), "")
    if ilk.count("\t") == 4:
        sys.path.extend((str(KOK / "tools"), str(KOK / "tools/kosucu")))
        from kosucu.rapor import oku as takim_oku
        return takim_oku(yol)[0]
    return kayitlari_oku(yol)


def karsilastir(taban, yuk, butceler):
    a, b = oku(taban), oku(yuk)
    ortak = a.sureler.keys() & b.sureler.keys()
    satirlar = []
    for ad in sorted(a.sureler.keys() | b.sureler.keys()):
        if not ad.startswith("calistir_"):
            continue
        if ad not in ortak or ad in a.hatalar or ad in b.hatalar or not a.sureler[ad]:
            print(f"Eşlenmemiş, başarısız veya tabanı sıfır: {ad}", file=sys.stderr)
            continue
        x, y = a.sureler[ad], b.sureler[ad]
        satirlar.append((ad, butceler.get(ad, "-"), x, y, y - x, y / x))
    if not satirlar:
        raise ValueError("Karşılaştırılabilir kapı yok")
    return sorted(satirlar, key=lambda s: (-s[4], s[0]))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("taban", type=Path, help="Yapay yüksüz zaman.tsv")
    p.add_argument("yuk", type=Path, help="Yüklü zaman.tsv")
    p.add_argument("--butce", type=Path, default=Path("test/kapi_butce.tsv"))
    v = p.parse_args()
    sonuc = karsilastir(v.taban, v.yuk, butceleri_oku(v.butce))
    yaz = csv.writer(sys.stdout, delimiter="\t", lineterminator="\n")
    yaz.writerow(("kapi", "butce_sn", "yuksuz_sn", "yuklu_sn", "uzama_sn", "yuk_duyarliligi"))
    for ad, butce, *sayilar in sonuc:
        yaz.writerow((ad, butce, *(f"{s:.3f}" for s in sayilar)))


if __name__ == "__main__":
    main()
