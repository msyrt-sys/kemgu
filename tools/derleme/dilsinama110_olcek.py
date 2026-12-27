"""Ölçek ölçümü. Süreyi konak yükü etkiler, kabul koşulu çıktıdır."""

import sys
from datetime import date
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory
from time import perf_counter

from dilsinama110_ortak import derle, karsilastir, kos, oku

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
    "sirali": (
        DIZI + "değişken s = hizli_sirala(d); yazdir_tam(s[0]+s[n-1]);",
        lambda n: n + 1,
    ),
    "dizi": (
        DIZI + "değişken s = sirala(d); yazdir_tam(s[0]+s[n-1]);",
        lambda n: n + 1,
    ),
    "istatistik": (
        DIZI + "göster(ist_medyan(d)); göster(ist_en_sik(d));",
        lambda n: f"{(n + 1) // 2}\n{n}",
    ),
    "temel/sayisal": (
        DIZI + "göster(medyan(d)); göster(en_sik(d));",
        lambda n: f"{(n + 1) // 2}\n{n}",
    ),
    "metin": (
        METIN
        + """değişken s = birlestir_liste(d, "ç");
        yazdir_tam(uzunluk(yansit(s)));""",
        lambda n: 3 * n - 2,
    ),
    "metin/arama": (
        """değişken s = tekrarla("a", n);
        değişken uzun = birlestir(tekrarla("a", n/2), "b");
        göster(indeks(s, uzun));
        göster(son_indeks(s, uzun));
        yazdir_tam(say(s, "aa"));
        yazdir_tam(dizi_boyut(bul_tum(s, "aaa")));
        yazdir_tam(dizi_boyut(bol_metin(s, "aa")));""",
        lambda n: f"-\n-\n{n // 2}\n{n // 3}\n{n // 2 + 1}",
    ),
    "eslem": (
        DIZI
        + """göster(eslem_indeks(d, 1));
        göster(eslem_bul(d, d, 1));
        yazdir_tam(eslem_bul_ya_da(d, d, -1, 9));
        yazdir_tam(eslem_boyut(eslem_sil_anahtar(d, 1)));
        yazdir_tam(eslem_boyut(eslem_sil_deger(d, d, 1)));""",
        lambda n: f"{n - 1}\n1\n9\n{n - 1}\n{n - 1}",
    ),
    "matris": (
        """değişken m = mat_olustur(n, 1, 2);
        değişken t = mat_transpoze(m, n, 1);
        değişken c = mat_carp(t, m, 1, n, 1);
        yazdir_tam(mat_al(c, 1, 0, 0));
        yazdir_tam(mat_al(mat_topla(m, mat_skaler_carp(m, 3)), 1, n-1, 0));""",
        lambda n: f"{4 * n}\n8",
    ),
    "zaman": (
        """değişken toplam = 0;
        değişken i = 0;
        iken i < n {
            toplam = toplam + haftanin_gunu(2000+i%400, 3, 1);
            i = i + 1;
        }
        yazdir_tam(toplam);""",
        lambda n: sum(date(2000 + i % 400, 3, 1).weekday() for i in range(n)),
    ),
    "json": (
        """değişken s = arg_al(2);
        eşleş json_ayristir(s) {
            tamam(v) => { yazdir_tam(metin_uzunluk(yaz(v))); }
            hata(_) => { ver 1; }
        }""",
        lambda n: n + 2,
    ),
    "regex": (
        """eşleş derle("a") {
        tamam(r) => { yazdir_tam(metin_uzunluk(degistir(&değişken r, arg_al(2), "ç"))); }
        hata(_) => { ver 1; }
    }""",
        lambda n: 2 * n,
    ),
}


def olc(klasor, mod, adet):
    govde, bekle = ISLER[mod]
    kaynak = (
        oku(f"stdlib/{mod.removesuffix('/arama')}.kem")
        + oku("test/stdlib/dalga110/ortak.kem").split("işlev dök")[0]
    )
    kaynak += (
        "işlev main() -> tam32 { değişken n = metin_tam(arg_al(1)) olarak tam32; "
        + govde
        + "ver 0; }"
    )
    exe = derle(klasor, kaynak, Path(mod).name)
    print(mod, end="", flush=True)
    for n in adet:
        ek = (
            ['"' + "a" * n + '"']
            if mod == "json"
            else ["a" * n]
            if mod == "regex"
            else []
        )
        sureler = []
        for _ in range(3):
            bas = perf_counter()
            sonuc = kos([exe, str(n), *ek], program=True, sure=15)
            sureler.append(perf_counter() - bas)
            karsilastir(mod, sonuc, f"{bekle(n)}\n".encode())
        print(f" {n}={1000 * median(sureler):.2f}", end="", flush=True)
    print(flush=True)


if __name__ == "__main__":
    with TemporaryDirectory(dir="build") as d:
        for ad in ISLER:
            olc(
                Path(d),
                ad,
                [500, 1000, 2000, 4000]
                if "--taban" in sys.argv
                else [12500, 25000, 50000, 100000],
            )
