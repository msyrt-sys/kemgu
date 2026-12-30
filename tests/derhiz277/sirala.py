"""Evre toplamlarıyla denetle. Birleşik lig ile tekil işleri iki kez sayma."""
from collections import Counter
import csv
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dokum import EVRE, ISLER, metin


def sirala(tsv, rapor):
    tablo = json.loads(metin(rapor))
    satir = list(csv.DictReader(metin(tsv).splitlines(), delimiter="\t"))
    if len(satir) != 38 or {s["girdi"] for s in satir} != set(tablo) or set(tablo) != {
            "derleyici", "masa", "kabuk", "lig", *ISLER}:
        raise ValueError("Eksik veya yinelenen girdi")
    toplam = Counter()
    for s in satir:
        ad = s["girdi"]
        if not (int(s["toplam"]) == sum(map(int, (s[e] for e in EVRE))) == sum(tablo[ad].values())):
            raise ValueError(ad)
        if ad != "lig":
            toplam.update(tablo[ad])
    print("girdi", "sıra", "işlev", "komut", "toplam", sep="\t")
    for ad, say in [("toplam", toplam), *tablo.items()]:
        for i, (fn, n) in enumerate(Counter(say).most_common(10), 1):
            print(ad, i, fn, n, sum(say.values()), sep="\t")


if __name__ == "__main__":
    sirala(*map(Path, sys.argv[1:]))
