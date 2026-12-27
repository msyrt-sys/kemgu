"""Ölçek ölçümü. Süreyi konak yükü etkiler, kabul koşulu çıktıdır."""
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory
from time import perf_counter
import sys

from dilsinama110_ortak import derle, kos, oku, karsilastir

DIZI = """
    değişken d: Dizi<tam32> = dizi_olustur(0);
    değişken i = 0;
    iken i < n { dizi_ekle(d, n-i); i = i + 1; }
"""
METIN = """
    değişken d: Dizi<metin> = dizi_olustur(0);
    değişken i = 0;
    iken i < n { dizi_ekle(d, "a"); i = i + 1; }
"""
ISLER = {
    "sirali": (DIZI+"değişken s = hizli_sirala(d); yazdir_tam(s[0]+s[n-1]);", lambda n:n+1),
    "dizi": (DIZI+"değişken s = sirala(d); yazdir_tam(s[0]+s[n-1]);", lambda n:n+1),
    "istatistik": (DIZI+"göster(ist_medyan(d)); göster(ist_en_sik(d));", lambda n:f"{(n+1)//2}\n{n}"),
    "temel/sayisal": (DIZI+"göster(medyan(d)); göster(en_sik(d));", lambda n:f"{(n+1)//2}\n{n}"),
    "metin": (METIN+'''değişken s = birlestir_liste(d, "ç");
        yazdir_tam(uzunluk(yansit(s)));''', lambda n:3*n-2),
    "json": ('''değişken s = arg_al(2);
        eşleş json_ayristir(s) {
            tamam(v) => { yazdir_tam(metin_uzunluk(yaz(v))); }
            hata(_) => { ver 1; }
        }''', lambda n:n+2),
    "regex": ('''eşleş derle("a") {
        tamam(r) => { yazdir_tam(metin_uzunluk(degistir(&değişken r, arg_al(2), "ç"))); }
        hata(_) => { ver 1; }
    }''', lambda n:2*n),
}


def olc(klasor, mod, adet):
    govde, bekle = ISLER[mod]
    kaynak = oku(f"stdlib/{mod}.kem") + oku("test/stdlib/dalga110/ortak.kem").split("işlev dök")[0]
    kaynak += "işlev main() -> tam32 { değişken n = metin_tam(arg_al(1)) olarak tam32; " + govde + "ver 0; }"
    exe = derle(klasor, kaynak, Path(mod).name)
    print(mod, end="", flush=True)
    for n in adet:
        ek = ['"'+"a"*n+'"'] if mod == "json" else ["a"*n] if mod == "regex" else []
        sureler = []
        for _ in range(3):
            bas = perf_counter()
            sonuc = kos([exe, str(n), *ek], program=True, sure=15)
            sureler.append(perf_counter()-bas)
            karsilastir(mod, sonuc, f"{bekle(n)}\n".encode())
        print(f" {n}={1000*median(sureler):.2f}", end="", flush=True)
    print(flush=True)


if __name__ == "__main__":
    with TemporaryDirectory(dir="build") as d:
        for ad in ISLER:
            olc(Path(d), ad, [500, 1000, 2000, 4000] if "--taban" in sys.argv
                else [12500, 25000, 50000, 100000])
