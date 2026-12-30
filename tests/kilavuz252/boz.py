"""Üç turda aynı bozma kümesini karşılaştır. Yalnız geçici kopyalar derlenir."""
from pathlib import Path
import shutil
import tempfile

from kapi import calistir, derle, kaynaklar, tablo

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


def olc():
    yollar = kaynaklar()
    sinamalar = tablo()
    # Ana kapıdaki ağ aktarımında da yazıcının çıktısı karşılaştırılır.
    for s in ("a", "çay", "ıhlamur", "123456789"):
        sinamalar["duyuru"].append((s, 0, f"{len(s.encode())}:{s}"))
    if sinamalar.keys() != BOZ.keys():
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
                for girdi, durum, cevap in sinamalar[ad]:
                    try:
                        calistir(ikili, [girdi], durum, cevap + "\n")
                    except ValueError as hata:
                        print(ad, i + 1, "kırmızı", hata)
                        break
                else:
                    print(ad, i + 1, "sessiz")
                ikili.unlink()


if __name__ == "__main__":
    olc()
