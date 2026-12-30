"""Üç turda aynı bozma kümesini karşılaştır. Yalnız geçici kopyalar derlenir."""
import argparse
from pathlib import Path
import shutil
import tempfile

from kapi import ILETILER, calistir, derle, kaynaklar, sinamalar

# Aynı uygulamanın üç farklı davranışını kaynakta tek tek değiştir.
BOZ = {
    "tepsi": [("n + 4", "n + 2"), ("n + 4", "n + 5"), ("n < 0", "n <= 0")],
    "saat": [("n / 60", "n / 61"), ("n >= 24", "n > 24"), ("n < 10", "n < 5")],
    "kasa": [("-6 * n", "6 * n"), ("ver 6 * n", "ver 5 * n"), ("n <= 0", "n < 0")],
    "pay": [("120 / n", "110 / n"), ("120 % n != 0", "120 % n == 0"), ("n <= 0", "n <= 1")],
    "fis": [('"F-"', '"T-"'), ('"iptal"', '"teslim"'), ("n == 0", "n <= 1")],
    "kuyruk": [("d[n - 1]", "d[0]"), ("metin_kirp(ad)", "ad"), ("temiz != \"\"", "doğru")],
    "teklif": [("yazdir_tam(f)", "yazdir_tam(f + 1)"), ("n < 1", "n < 0"), ("n < 1", "n < 2")],
    "mutfak": [("n + 7", "n + 6"), ("n + 7", "n + 8"), ("n < 0", "n <= 0")],
    "duyuru": [("n olarak", "(n + 1) olarak"), ("n > 9", "n > 10"), ("n < 1", "n <= 1")],
    "raf": [("kalan + 1", "kalan + 2"), ("dolu[i] = doğru", "dolu[i] = yanlış"), ("i >= dizi_boyut(dolu)", "i >= 4")],
    "stok": [("n + 1", "n + 2"), ("n - 1", "n + 1"), ("n == 0", "n == 1")],
    "tabela": [("metin_buyuk_tr(ad)", "ad"), ("metin_kirp(girdi())", "girdi()"), ("ad == \"\"", "ad != \"\"")],
}


def olc(tur):
    sessiz = []
    yollar = kaynaklar()
    ornekler = sinamalar(tur)
    # Ana kapıdaki ağ aktarımında da yazıcının çıktısı karşılaştırılır.
    for s in ILETILER:
        ornekler["duyuru"].append((s, 0, f"{len(s.encode())}:{s}"))
    if ornekler.keys() != BOZ.keys():
        raise ValueError("Bozma listesi uygulamalarla farklı")
    with tempfile.TemporaryDirectory(dir="build") as td:
        d = Path(td)
        shutil.copyfile(yollar["giris"], d / "giris.kem")
        for ad, degisimler in BOZ.items():
            asil = yollar[ad].read_text(encoding="utf-8")
            kaynak = d / yollar[ad].name
            for i, (eski, yeni) in enumerate(degisimler):
                if asil.count(eski) != 1:
                    raise ValueError((ad, eski))
                kaynak.write_text(asil.replace(eski, yeni), encoding="utf-8", newline="")
                ikili = derle(kaynak, d)
                for girdi, durum, cevap in ornekler[ad]:
                    try:
                        calistir(ikili, [girdi], durum, cevap + "\n")
                    except ValueError as hata:
                        print(ad, i + 1, "kırmızı", hata)
                        break
                else:
                    sessiz.append((ad, i + 1))
                    print(ad, i + 1, "sessiz")
                ikili.unlink()
    if tur == 3 and sessiz:
        raise SystemExit(f"Yakalanmayan bozmalar {sessiz}")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("tur", type=int, nargs="?", choices=(1, 2, 3), default=3)
    olc(p.parse_args().tur)
