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


def ozet(girdi, cikti):
    """Teslim kaydında aynı programın sonucunu bütün maddeler için bir kez yaz."""
    gruplar = {}
    for satir in csv.DictReader(girdi, delimiter="\t"):
        anahtar = tuple(satir[k] for k in ("örnek", "tür", "beklenen", "ölçülen"))
        gruplar.setdefault(anahtar, []).append(satir["madde"])
    if not gruplar or len({g[0] for g in gruplar}) != len(gruplar):
        raise ValueError("Boş rapor veya aynı örnek için birden çok hüküm")
    yaz = csv.writer(cikti, delimiter="\t", lineterminator="\n")
    yaz.writerow(("maddeler", "örnek", "tür", "beklenen", "ölçülen"))
    for g, maddeler in sorted(gruplar.items()):
        yaz.writerow((",".join(sorted(maddeler)), *g))


if __name__ == "__main__":
    import sys
    with open(sys.argv[1], encoding="utf-8", newline="") as girdi:
        ozet(girdi, sys.stdout)
