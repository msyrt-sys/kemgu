"""Makine ve hızlandırıcı başına başarılı kapı sürelerinin medyanını tutar."""
import csv
from hashlib import sha256
import json
import math
from pathlib import Path
from statistics import median

TOHUM = Path(__file__).with_name("sureler.tsv")
TAKIM_TABANI = TOHUM.parents[2] / "test/olcum/takim208.tsv"
ORNEK_SAYISI = 7
# Seri açılış ve NVMe'nin WSL2 ölçümlerinde tutarlı KVM kazancı görülmedi.
WSL_TCG_KAPILARI = {"calistir_kem_os_x86", "calistir_bm_x86_nvme"}


def takim_tohumu(yol=TAKIM_TABANI, *, yeni=True):
    if not yol.exists():
        return {}
    with yol.open(encoding="utf-8", newline="") as f:
        sonuc = {}
        for s in csv.DictReader(f, delimiter="\t"):
            if s["katman"] != "kök" or s["sn"] == "-":
                continue
            sn = float(s["sonra_sn"] if yeni and s["sonra_sn"] != "-" else s["sn"])
            if not math.isfinite(sn) or sn < 0 or s["hedef"] in sonuc:
                raise ValueError(f"Geçersiz takım süresi: {s['hedef']}")
            sonuc[s["hedef"]] = sn
        return sonuc


def profil(adres, *, wsl=False, tcg=False):
    if adres == "yerel":
        return adres
    kip = "tcg" if tcg else "auto"
    # Adres raporlara yazılmadan, birden çok koşucunun geçmişi ayrı tutulur.
    konak = sha256(adres.encode()).hexdigest()[:16]
    return f"{'wsl' if wsl else 'uzak'}-{konak}-{kip}"


def olcumler(yol):
    with yol.open(encoding="utf-8", newline="") as f:
        for satir in csv.DictReader(f, delimiter="\t"):
            if satir["kod"] != "0":
                continue
            sure = float(satir["sure_sn"])
            if satir["kapi"].startswith("calistir_") and math.isfinite(sure) and sure > 0:
                yield satir["konum"], satir["kapi"], sure


def gecmisi_oku(yol):
    try:
        return json.loads(yol.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}


def tohum_sureleri():
    konaklar = {}
    with TOHUM.open(encoding="utf-8", newline="") as f:
        for satir in csv.DictReader(f, delimiter="\t"):
            for konak in ("yerel", "wsl-auto", "wsl-tcg"):
                sure = satir[konak]
                if sure != "-":
                    konaklar.setdefault(konak, {})[satir["kapi"]] = float(sure)
    return konaklar


def medyanlar(gecmis, kimlikler, tohum=True):
    baslangic = tohum_sureleri() if tohum else {}
    sonuc = []
    for kimlik in kimlikler:
        tur, _, kip = kimlik.partition("-")
        kaynak = f"wsl-{kip.rsplit('-', 1)[-1]}" if tur == "wsl" else kimlik
        tohum_olcum = baslangic.get(kaynak, {})
        if kaynak == "wsl-auto":
            tohum_olcum = {**tohum_olcum, **{ad: sure for ad, sure in baslangic.get("wsl-tcg", {}).items()
                                          if ad in WSL_TCG_KAPILARI}}
        sonuc.append({**tohum_olcum,
                      **{ad: median(s) for ad, s in gecmis.get(kimlik, {}).items() if s}})
    return sonuc


def kaydet(yol, kapilar, kimlikler):
    gecmis = gecmisi_oku(yol)
    for konum, ad, sure in olcumler(kapilar):
        kimlik = kimlikler.get(konum)
        if kimlik is None:
            continue
        olculer = gecmis.setdefault(kimlik, {}).setdefault(ad, [])
        olculer.append(sure)
        del olculer[:-ORNEK_SAYISI]
    yol.parent.mkdir(parents=True, exist_ok=True)
    gecici = yol.with_suffix(".yeni")
    gecici.write_text(json.dumps(gecmis, sort_keys=True) + "\n", encoding="utf-8")
    gecici.replace(yol)


def oranlar(siniflar, yerel, uzak, *, wsl=False):
    ortak = {}
    for ad in yerel.keys() & uzak.keys() & siniflar.keys():
        if yerel[ad] >= 1 and uzak[ad] >= 1:
            ortak.setdefault(siniflar[ad], []).append(uzak[ad] / yerel[ad])
    # İki yeşil bölünmüş ara takımın ortak x86 kapıları ilk planı besler.
    taban = 1.69 if wsl else 1.0
    return {sinif: median(s) if len(s := ortak.get(sinif, ())) >= 3 else taban
            for sinif in set(siniflar.values())}
