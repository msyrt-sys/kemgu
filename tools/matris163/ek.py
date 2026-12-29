"""DT kuralları aynı kalırken sonuçları ayıran ikinci girdi kümesi."""

from dataclasses import replace


def ek_havuz(durumlar):
    for d in durumlar:
        if d.sinif != "geçerli":
            continue
        if d.aile:
            continue
        a, b = d.ilk, d.yeni
        if d.tip == "tam64":
            a, b = -(2**40 + b), 2**33 + 1
        elif d.tip in {"tam8", "tam32"}:
            a, b = -a, b * 2
        elif d.tip == "dtam64":
            a, b = 2**36 + b, 2**37 + 1
        elif d.tip.startswith("kesirli"):
            a, b = -a, 0.5
        elif d.tip == "metin":
            a, b = a[::-1], a
        elif d.tip == "üçlü":
            a, b = [-a[2], -a[1], a[0]], a
        elif d.tip == "dizi":
            a, b = [-a[0]], a
        elif d.tip in {"kutu", "sonuç", "seçim", "çeşit"}:
            a, b = -a, a
        else:
            a, b = b, a
        # Yerel ikiz de aynı değişikliği yapmalı. Dizi öğesinin alanına
        # yazmak belirsiz olduğu için o çiftte iki taraf da bütünü değiştirir.
        alan = d.islem == "kopya" and d.tip in {"üçlü", "kutu"} and d.yer != "öğe"
        yield replace(d, ilk=a, yeni=b, ek=True, alan_kopyasi=alan)
