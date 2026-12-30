"""Her maddeye bağlanan bütün sonuçları tek bir koşumdan raporla."""
import csv
import ayrisma
from tempfile import NamedTemporaryFile


def satirlar(veri, tablo, olcum):
    for madde, (kabul, ret) in tablo.items():
        for tur, adlar in (("kabul", kabul), ("ret", ret)):
            if not adlar:
                raise ValueError(f"{madde} {tur} örneksiz")
            for ad in adlar:
                if ad not in olcum:
                    raise ValueError(f"{madde} {ad} ölçülmedi")
                bek, sonuc = olcum[ad]
                yield madde, veri[madde], tur, ad, bek, sonuc


def rapor(veri, tablo, olcum):
    satir = list(satirlar(veri, tablo, olcum))
    satir.append((ayrisma.MADDE, veri[ayrisma.MADDE], "ayrışma", "C239-001", *olcum["C239-001"]))
    if {s[0] for s in satir} != veri.keys() or not satir:
        raise ValueError("Sonuç tablosunda eksik madde")
    with NamedTemporaryFile(mode="w", encoding="utf-8", newline="", dir="build",
                            prefix="uygunluk239-", suffix=".tsv", delete=False) as f:
        yaz = csv.writer(f, delimiter="\t", lineterminator="\n")
        yaz.writerow(("madde", "cümle", "tür", "örnek", "beklenen", "ölçülen"))
        yaz.writerows(satir)
    print(f"{len(satir)} bağ, sonuç tablosu {f.name}")
