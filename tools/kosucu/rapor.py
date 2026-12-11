"""Ölçümlü takım raporuna sınıf, kip ve iş verimi ekler."""
import argparse
from collections import defaultdict
from functools import cache
import json
import math
import os
from pathlib import Path
import sys

KOK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KOK / "test"))
sys.path.insert(0, str(KOK / "tools/kapi"))
from make_tarifleri import tarifleri_oku
from olcum import cpu_ozeti, make_is_sayisi
from siniflar import dogrula
from zaman_raporu import Olcum, bicim, butceleri_oku, kayitlari_oku, raporla


def oku(yol):
    sonuc = Olcum()
    siniflar = {}
    with yol.open(encoding="utf-8") as girdi:
        for no, satir in enumerate(girdi, 1):
            if not satir.strip():
                continue
            try:
                ad, bas, son, kod, sinif = satir.rstrip("\r\n").split("\t")
                bas, son, kod = float(bas), float(son), int(kod)
                if not ad or not math.isfinite(bas) or not math.isfinite(son) or son < bas:
                    raise ValueError("geçersiz hedef veya süre")
                if sinif not in {"x86-qemu", "arm-qemu", "derleyici", "diger"}:
                    raise ValueError("geçersiz kapı sınıfı")
                if siniflar.setdefault(ad, sinif) != sinif:
                    raise ValueError("aynı kapı birden fazla sınıfta")
            except ValueError as hata:
                raise ValueError(f"{yol}:{no}: bozuk zaman kaydı ({hata})") from hata
            sonuc.kaydet(ad, bas, son, kod)
    return sonuc, siniflar


def bagimlilik_zinciri(tarifler, sureler, hedef="test_tumu"):
    """Make grafiğinde ölçülen önkoşul sürelerinin en uzun zincirini bulur."""
    etkin = set()

    @cache
    def zincir(ad):
        if ad in etkin:
            raise ValueError(f"önkoşul grafiğinde döngü: {ad}")
        etkin.add(ad)
        deps = tarifler[ad].onkosullar if ad in tarifler else ()
        once, dizi = max((zincir(d) for d in deps), default=(0, ()))
        etkin.remove(ad)
        sure = sureler.get(ad, 0)
        return once + sure, (*dizi, ad) if sure else dizi

    return zincir(hedef)


def bolum_butceleri(kayit, butceler, tarifler):
    """Bölünmüş şemsiyenin eski bütçesini aynı konaktaki duvar aralığına uygular."""
    asim = False
    for ad, butce in butceler.items():
        tarif = tarifler.get(ad)
        if not tarif or tarif.komut:
            continue
        bolumler = [d for d in tarif.onkosullar if d.startswith(ad + "_bolum_")]
        if not bolumler or not all(d in kayit.araliklar for d in bolumler):
            continue
        araliklar = [kayit.araliklar[d] for d in bolumler]
        sure = max(son for _, son in araliklar) - min(bas for bas, _ in araliklar)
        if sure > butce:
            print(f"  ⚠ ŞEMSİYE BÜTÇESİ {ad} ({sure:.3f} sn > {butce} sn)")
            asim = True
    return asim


def makine_raporu(ad, dizin, tarifler, kayit):
    kaynaklar = json.loads((dizin / "kaynaklar.json").read_text(encoding="utf-8"))
    mib = kaynaklar["kullanilabilir_mib"]
    bellek = f"{mib} MiB" if mib is not None else "bellek ölçümü yok"
    print(f"  {ad}: {kaynaklar['cpu']} CPU · {bellek} · -j{kaynaklar['is']}")
    ham = dizin / "zaman.ham.tsv"
    sureler = kayitlari_oku(ham).sureler if ham.is_file() else kayit.sureler
    sure, zincir = bagimlilik_zinciri(tarifler, sureler)
    if zincir:
        print(f"    Ölçülen önkoşul zinciri ({bicim(sure)}): " + " → ".join(zincir))
    yol = dizin / "cpu.procstat"
    if yol.is_file():
        cpu, bos, aralik = cpu_ozeti(yol)
        if cpu is not None:
            print(f"    CPU doluluğu %{cpu:.1f} · boşta eşdeğeri {bicim(bos)} / {bicim(aralik)}")


def yerel_kapilari_yaz(yol, tarifler, kayit):
    from takim import planla

    siniflar = dogrula(tarifler)
    parca, = planla(tarifler, siniflar)
    satirlar = ["kapi\tsinif\tkonum\thizlandirici\tsure_sn\tkod"]
    for ad, sinif in sorted(siniflar.items()):
        olcum_adi = "test" if ad == "calistir_lexer_test" else ad
        if olcum_adi in kayit.sureler:
            durum = "hata" if olcum_adi in kayit.hatalar else "0"
        elif ad in parca.tarifli:
            durum = "eksik"
        else:
            durum = "önbellek" if ad in parca.onbellekli else "şemsiye"
        sure = kayit.sureler.get(olcum_adi, 0)
        satirlar.append(f"{ad}\t{sinif}\tyerel\t-\t{sure:.6f}\t{durum}")
    yol.write_text("\n".join(satirlar) + "\n", encoding="utf-8")


def goster(kayit, siniflar, butceler, build, adet, kip, duvar, is_sayisi, *, makineler=(), tarifler=None):
    print(f"Takım kipi: {kip}")
    if duvar is not None and kayit.sureler:
        kayit.bitis = kayit.baslangic + duvar
    siki = os.environ.get("ZAMAN_BUTCE_SIKI") == "1"
    kod = raporla(kayit, butceler, build, adet, siki)
    if bolum_butceleri(kayit, butceler, tarifler or {}) and siki:
        kod = 3
    kapilar = {ad: sure for ad, sure in kayit.sureler.items() if ad.startswith("calistir_")}
    toplamlar = defaultdict(float)
    for ad, sure in kapilar.items():
        toplamlar[siniflar[ad]] += sure
    print("  Sınıf toplamları: " + " · ".join(f"{s} {bicim(toplamlar[s])}" for s in
                                              ("x86-qemu", "arm-qemu", "derleyici", "diger")))
    if kapilar:
        ad, sure = max(kapilar.items(), key=lambda p: p[1])
        print(f"  Kritik yol (en uzun kapı): {ad} {bicim(sure)}")
    for ad, dizin in makineler:
        makine_raporu(ad, dizin, tarifler, kayit)
    duvar = kayit.duvar if duvar is None else duvar
    if duvar:
        verim = 100 * sum(kapilar.values()) / (duvar * is_sayisi)
        print(f"  Paralellik verimi: %{verim:.1f} · {is_sayisi} make işi")
    return kod


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("zaman", type=Path)
    p.add_argument("build", type=Path)
    p.add_argument("adet", type=int, nargs="?", default=15)
    p.add_argument("--butce", type=Path, default=KOK / "test/kapi_butce.tsv")
    p.add_argument("--kip", choices=("yerel", "bölünmüş"), default="yerel")
    p.add_argument("--duvar", type=float)
    p.add_argument("--is", dest="is_sayisi", type=int)
    p.add_argument("--makine", action="append", nargs=2, default=[], metavar=("AD", "DİZİN"))
    p.add_argument("--yerel-kapilar", type=Path)
    a = p.parse_args()
    if a.duvar is not None and (not math.isfinite(a.duvar) or a.duvar <= 0):
        p.error("duvar süresi pozitif olmalı")
    if a.is_sayisi is None:
        a.is_sayisi = make_is_sayisi(os.environ.get("MAKEFLAGS", ""))
    if a.is_sayisi < 1:
        p.error("iş sayısı pozitif olmalı")
    try:
        kayit, siniflar = oku(a.zaman)
        makineler = [(ad, Path(dizin)) for ad, dizin in a.makine]
        tarifler = tarifleri_oku(KOK)
        if a.yerel_kapilar:
            yerel_kapilari_yaz(a.yerel_kapilar, tarifler, kayit)
        return goster(kayit, siniflar, butceleri_oku(a.butce), a.build, a.adet, a.kip, a.duvar,
                      a.is_sayisi, makineler=makineler, tarifler=tarifler)
    except (OSError, ValueError) as hata:
        p.exit(2, f"Zaman raporu üretilemedi: {hata}\n")


if __name__ == "__main__":
    sys.exit(main())
