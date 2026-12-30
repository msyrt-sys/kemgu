"""İki yolun da aynı yanlış sonucu vermesine karşı Python ile hesapla."""
from bisect import bisect_left, bisect_right
from math import isqrt
from statistics import median, mode

from aritmetik import dene


def denetle():
    bas = """kullan stdlib::temel::sayisal::*;
kullan stdlib::temel::karsilastir::{en_kucuk_dizi, en_buyuk_dizi};
kullan stdlib::istatistik::*;
kullan stdlib::dizi::{toplam_tam, min_tam, maks_tam, indeks_bul};
kullan stdlib::arama::*;
kullan stdlib::sirali::{sirali_konum};
işlev sec(x: seçimlik<tam32>) {
    eşleş x { hiç => { yazdir_metin("yok"); } değer(n) => { yazdir_tam(n); } }
}
işlev hesap(xs: Dizi<tam32>) {
    yazdir_tam(toplam_tam(xs));
    yazdir_tam(dizi_toplam(xs));
    yazdir_tam(ist_toplam(xs));
    yazdir_tam(dizi_ortalama(xs));
    sec(ist_ortalama(xs));
    sec(medyan(xs)); sec(ist_medyan(xs));
    sec(en_sik(xs)); sec(ist_en_sik(xs));
    sec(min_tam(xs)); sec(dizi_min(xs)); sec(en_kucuk_dizi(xs));
    sec(maks_tam(xs)); sec(dizi_maks(xs)); sec(en_buyuk_dizi(xs));
    yazdir_tam(std_sapma(xs)); sec(ist_std_sapma(xs));
    sec(ist_aralik(xs)); sec(ist_varyans(xs));
    sec(indeks_bul(xs, 2)); sec(dogrusal_ara(xs, 2));
    yazdir_tam(alt_sinir(xs, 2)); yazdir_tam(sirali_konum(xs, 2));
    yazdir_tam(ust_sinir(xs, 2));
}
işlev main() -> tam32 {
    değişken bos: Dizi<tam32> = dizi_olustur(0);
"""
    satirlar = []
    bozuk = []
    for xs in [[], [2], [-6, 1], [1, 2, 2, 3, 3], [-2147483648, 2147483647], list(range(-16, 17))]:
        d = str(xs) if xs else "bos"
        bas += f"    hesap({d});\n"
        ort = int(sum(xs)/len(xs)) if xs else 0
        acik = max(xs)-min(xs) if xs else 0
        var = sum((x-ort)**2 for x in xs)//len(xs) if xs else 0
        satirlar.extend([sum(xs)]*3 + [ort, ort if xs else "yok"])
        satirlar.extend([int(median(xs))]*2 + [mode(xs)]*2 + [min(xs)]*3 + [max(xs)]*3
                        if xs else ["yok"]*10)
        satirlar.extend([isqrt(var), isqrt(var) if xs else "yok"])
        satirlar.extend(v if xs and v < 2**31 else "yok" for v in (acik, var))
        satirlar.extend([xs.index(2) if 2 in xs else "yok"]*2)
        bozuk.extend(satirlar[len(bozuk):] + [bisect_left(xs, 2)] + [bisect_right(xs, 2)]*2)
        satirlar.extend([bisect_left(xs, 2)]*2 + [bisect_right(xs, 2)])
        if max(acik, var) < 2**31:
            bas += f"    yazdir_tam(dizi_aralik({d})); yazdir_tam(varyans({d}));\n"
            satirlar.extend([acik, var])
            bozuk.extend([acik, var])
    kod = bas + "    ver 0;\n}\n"
    dene("eş işlevler", kod, satirlar)
    dene("ilk uygun konum", kod, satirlar, bozma=(
        "sirali", "eğer xs[orta] < hedef", "eğer xs[orta] <= hedef"), neden="".join(f"{x}\n" for x in bozuk).encode())


if __name__ == "__main__":
    denetle()
