"""Dalga 178 öncesi seçimi aynı dosya evreninde yeniden ölç. Kapı çalıştırmaz."""

import argparse
import csv
from collections import Counter
from pathlib import Path

from kapi_haritasi import KOK, harita_oku, tutan_desenler
from kapi_secici import TAM, git, kurallari_oku, sec, yollar
from make_tarifleri import onkosul_agaci, tarifleri_oku


def taban_oku(taban):
    ref = git(KOK, "rev-parse", "--verify", "--end-of-options",
              taban + "^{commit}").decode("ascii").strip()
    dosyalar = yollar(git(KOK, "ls-tree", "-rz", "--name-only", ref))
    parcalar = sorted(y for y in dosyalar if y.startswith("test/kapi_haritasi.d/")
                      and y.endswith(".tsv"))
    parcalar.append("tools/kapi/surucu_kapilari.tsv")
    metin = "\n".join(git(KOK, "show", f"{ref}:{y}").decode("utf-8") for y in parcalar)
    return dosyalar, kurallari_oku(metin)


def eski(kurallar, tutan):
    # Yalnız karşılaştırmada kullanılan eski öncelik. + tek başına kısa seçim yapmaz.
    ilk = next((d for d in tutan if not d.startswith("+")), None)
    kullanilan = [d for d in tutan if d == ilk or d.startswith("+")]
    kapilar = set().union(*(kurallar[d] for d in kullanilan))
    return kullanilan, TAM if ilk is None or "test_tumu" in kapilar else kapilar


def liste(adlar):
    return " ".join(sorted(adlar))


def yaz(yol, baslik, satirlar):
    with yol.open("w", encoding="utf-8", newline="") as f:
        tablo = csv.writer(f, delimiter="\t", lineterminator="\n")
        tablo.writerow(baslik.split())
        tablo.writerows(satirlar)


def tabani_olc(dizin, dosyalar, kurallar):
    gorulen, secilen = Counter(), Counter()
    kayit = {}
    for yol in dosyalar:
        tutan = list(tutan_desenler(kurallar, yol))
        kullanilan, kapilar = eski(kurallar, tutan)
        gorulen.update(tutan)
        secilen.update(kullanilan)
        kayit[yol] = kapilar
    olu = [(d, gorulen[d], liste(k)) for d, k in kurallar.items() if not secilen[d]]
    yaz(dizin / "olu.tsv", "desen dosya kapilar", olu)
    print(f"{len(dosyalar)} dosya, {len(kurallar)} satır, {len(olu)} ölü "
          f"({len(gorulen) - len(secilen)} gölgede, {len(kurallar) - len(gorulen)} yolsuz)")
    return kayit


def karsilastir(dizin, once, sonra):
    with (KOK / "test/kapi_butce.tsv").open(encoding="utf-8") as f:
        butce = {s["kapi"]: int(s["butce_sn"]) for s in csv.DictReader(f, delimiter="\t")}
    tarifler = tarifleri_oku(KOK)
    tum = {k for k in onkosul_agaci(tarifler, "test_tumu") if k.startswith("calistir_")}

    def ac(hedefler):
        return tum if hedefler == TAM else hedefler

    def fark(yol):
        return ac(sonra[yol]) - ac(once[yol]), ac(once[yol]) - ac(sonra[yol])

    def satir(yol, kapilar):
        adlar = ac(kapilar)
        return (yol, liste(kapilar), len(adlar), sum(butce[k] for k in adlar & butce.keys()),
                len(adlar - butce.keys()))

    for ad, kayit in (("eski", once), ("yeni", sonra)):
        tablo = [satir(y, k) for y, k in kayit.items()]
        yaz(dizin / f"{ad}.tsv", "yol kapilar adet butce_sn butcesiz", tablo)
        for grup, satirlar in (("tümü", tablo), ("tekil", [s for s in tablo if s[1] != "test_tumu"])):
            n = len(satirlar)
            en = max(satirlar, key=lambda s: (s[2], s[3]))
            uzun = max(satirlar, key=lambda s: s[3])
            print(f"{ad} {grup} ({n}): ortalama {sum(s[2] for s in satirlar)/n:.3f} kapı, "
                  f"{sum(s[3] for s in satirlar)/n:.3f} sn, "
                  f"{sum(s[4] for s in satirlar)/n:.3f} bütçesiz. "
                  f"En çok {en[0]} ({en[2]} kapı, {en[3]} sn, {en[4]} bütçesiz), "
                  f"en uzun {uzun[0]} ({uzun[3]} sn).")
    farklar = [(y, *fark(y)) for y in once if once[y] != sonra[y]]
    yaz(dizin / "fark.tsv", "yol eklenen kayip",
        ((y, liste(e), liste(k)) for y, e, k in farklar))
    ekler = Counter(k for _, e, _ in farklar for k in e)
    yaz(dizin / "kazanilan.tsv", "kapi dosya", sorted(ekler.items()))
    print(f"{len(farklar)} dosya değişti, {len(ekler)} ayrı kapı, {sum(ekler.values())} ek bağ.")
    if any(k for _, _, k in farklar):
        raise ValueError("Kapı kaybı var, fark.tsv dosyasını inceleyin")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--taban", required=True, help="Eski haritanın çift kaydı giderilmiş sürümü")
    p.add_argument("--dizin", type=Path, default=KOK / "build/kapi178")
    a = p.parse_args()
    a.dizin.mkdir(parents=True, exist_ok=True)
    dosyalar, kurallar = taban_oku(a.taban)
    once = tabani_olc(a.dizin, dosyalar, kurallar)
    yeni = kurallari_oku(harita_oku())
    sonra = {y: sec(yeni, [y])[0] for y in dosyalar}
    karsilastir(a.dizin, once, sonra)


if __name__ == "__main__":
    main()
