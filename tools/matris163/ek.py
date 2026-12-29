"""DT kuralları aynı kalırken sonuçları ayıran ikinci girdi kümesi."""

from dataclasses import replace


def ek_havuz(durumlar):
    for d in durumlar:
        if d.sinif != "geçerli":
            continue
        if d.aile == "bağlam":
            # Dış seçimlik etiketini koru, iç yükün genişliğini ve işaretini değiştir.
            if d.islem == "değer":
                sayi = {"tam8": -117, "tam64": -(2**40 + 3), "dtam64": 2**39 + 5,
                        "kesirli32": 16385, "üçlü": 2**35 + 7, "iç_seçim": -(2**38 + 9)}
                yield replace(d, ilk=sayi[d.tip], ek=True)
            continue
        if d.aile == "sıra":
            # Sağ yanın değeri bu kez sol ile aynı. Adımı yalnız günlük ayırabilir.
            if d.yer == "kısa_devre" and not d.islem.endswith("_sabit"):
                yield replace(d, yeni=d.ilk, ek=True)
            continue
        if d.aile == "yazma":
            if d.islem == "öğe":
                yield replace(d, ilk=2**35 + 1, yeni=-(2**39 + 3), ek=True)
            if d.islem in {"kopyala", "ikinci"} and d.tip in {"tam8", "tam64", "dtam64"}:
                yield replace(d, ilk=d.yeni, yeni=d.ilk, ek=True)
            continue
        if d.aile == "geçici" and d.islem != "f":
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
