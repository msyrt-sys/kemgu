"""Hüküm değişimini tanı veya konum değişiminden ayır."""
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from time import monotonic

from isaretle import kur
from yuzey import esitlik, yuzey

TABLO = Path("tests/kural/noktalar.tsv")
IZ = re.compile(rb'K95=(\d+)\r?\n')
PANIK = {"SERIT": b"vektor", "BOLME": b"sifir_bolme", "KAYDIRMA": b"kaydirma"}


def karar(d, sonuc):
    rc, cikti, hata = sonuc
    if d.kip == "--checkdump":
        return tuple(tuple(x.split(b"\t")) for x in cikti.splitlines() if x != b"OK")
    if d.kip == "--bagimliliklar":
        return rc
    if rc:
        raise ValueError(f"{d.ad} IR üretilemedi {hata[:150]!r}")
    return Counter(re.findall(rb'call void @kdl_panik\(ptr @\.str\.(\w+)_panik\)|'
                              rb'call \w+ @kdl_(dizi_(?:al|yaz)_\w+|kod_gecerli|kod_metin)\(', cikti))


def etki(d, once, sonra, p):
    if d.kip == "--llvm":
        # Salt IR farkı yeterli değildir. İlgili korumanın azaldığını doğrula.
        if p.kod in PANIK:
            anahtar = (PANIK[p.kod], b"")
            return "yakalandı" if once[anahtar] > sonra[anahtar] else "aynı"
        if any(k[1].startswith(p.kod.lower().encode()) and once[k] > sonra[k] for k in once):
            return "yakalandı"
    elif p.tur == "muafiyet":
        if not once and sonra:
            return "yakalandı"
    elif once and not sonra:
        return "yakalandı"
    if d.kip == "--checkdump" and once != sonra:
        silinen = Counter(once) - Counter(sonra)
        if any(a[1] == b[1] for a in silinen for b in sonra):
            return "gizli"
        return "değişti"
    return "aynı"


def tara(der, noktalar, deneyler, isci):
    def izle(d):
        rc, cikti, hata = d.kos(der, "iz")
        iz = {int(x) for x in IZ.findall(hata)}
        if iz - noktalar.keys():
            raise ValueError(f"Bilinmeyen iz {iz - noktalar.keys()}")
        # IR yolunda da tip kapısı çalışır; çift sayma.
        iz = {n for n in iz if (noktalar[n].tur == "çalışma") == (d.kip == "--llvm")}
        if not iz:
            return None, iz
        return karar(d, (rc, cikti, IZ.sub(b"", hata))), iz

    def dene(cift):
        d, n = cift
        sonra = karar(d, d.kos(der, f",{n},"))
        return etki(d, temel[d], sonra, noktalar[n])

    temel, ates, durum = {}, defaultdict(list), defaultdict(dict)
    with ThreadPoolExecutor(isci) as havuz:
        for d, (kar, iz) in zip(deneyler, havuz.map(izle, deneyler)):
            temel[d] = kar
            for n in iz:
                ates[n].append(d)
        print(f"İz {len(ates)}/{len(noktalar)}", flush=True)
        isler = [(d, n) for n in noktalar for d in ates[n]]
        for (d, n), sonuc in zip(isler, havuz.map(dene, isler)):
            durum[n][d] = sonuc
    print(f"Tekil deney {len(isler)}", flush=True)
    return temel, durum


def rapor(noktalar, durum):
    satirlar = ["nokta\tkod\tişlev\tsıra\ttür\tdosya\tilk_test\tsınıf"]
    for n, p in noktalar.items():
        sonuclar = durum[n]
        ilk = next((d.ad for d, h in sonuclar.items() if h == "yakalandı"), "-")
        tur = next((h for h in ("yakalandı", "gizli", "değişti", "aynı")
                    if h in sonuclar.values()), "izsiz")
        satirlar.append("\t".join(map(str, [n, p.kod, p.islev, p.sira, p.tur,
                                            len(sonuclar), ilk, tur])))
    print(dict(Counter(x.split("\t")[-1] for x in satirlar[1:])), flush=True)
    return "\n".join(satirlar) + "\n"
