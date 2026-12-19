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
from sureler import gecmisi_oku, kaydet, medyanlar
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
    ozet = dizin / "profil.json"
    if ozet.is_file():
        from profil import raporla as profil_raporu
        profil_raporu(json.loads(ozet.read_text(encoding="utf-8")))
    acilis = dizin / "acilis.json"
    if acilis.is_file():
        tekrarlar = json.loads(acilis.read_text(encoding="utf-8"))
        if tekrarlar:
            print("    Açılış yeniden ölçümü (derleyici başına en çok 1) " +
                  " · ".join(f"{ad} {n}/1" for ad, n in sorted(tekrarlar.items())))
        elif "calistir_bm_x86_acilis_suresi" in kayit.sureler:
            print("    Açılış yeniden ölçümü kaydı yok")
    ham = dizin / "zaman.ham.tsv"
    kayit = kayitlari_oku(ham) if ham.is_file() else kayit
    sure, zincir = bagimlilik_zinciri(tarifler, kayit.sureler)
    if zincir:
        print(f"    Ölçülen önkoşul zinciri ({bicim(sure)}): " + " → ".join(zincir))
    yol = dizin / "cpu.procstat"
    if yol.is_file():
        cpu, bos, aralik = cpu_ozeti(yol)
        if cpu is not None:
            print(f"    CPU doluluğu %{cpu:.1f} · boşta eşdeğeri {bicim(bos)} / {bicim(aralik)}")
    return kayit


def en_uzun_kapilar(makine_kayitlari):
    sirali = []
    for konum, kayit in makine_kayitlari:
        for ad, sure in kayit.sureler.items():
            if ad.startswith("calistir_"):
                ilk, son = kayit.araliklar[ad]
                sirali.append((sure, konum, ad, ilk - kayit.baslangic, son - kayit.baslangic))
    return sorted(sirali, key=lambda s: (-s[0], s[1], s[2]))[:10]


def kosum_olaylari(dizin):
    evreler = json.loads((dizin / "evreler.json").read_text(encoding="utf-8"))
    bitisler = {}
    for ad, (_, son) in evreler.items():
        makine = "yerel" if ad.startswith("yerel-yedek-") else ad
        bitisler[makine] = max(son, bitisler.get(makine, 0))
    son = max(bitisler.values(), default=0)
    for ad, bitis in sorted(bitisler.items()):
        print(f"  {ad}: koordinasyon başlangıcından bitiş {bicim(bitis)} · diğer tarafı bekleme {bicim(son - bitis)}")
    yedek = dizin / "yedekler.json"
    if yedek.is_file():
        for ad, neden in json.loads(yedek.read_text(encoding="utf-8")).items():
            print(f"  {ad}: {neden}. Doğrulanamayan kapılar Spark'ta yeniden çalıştırıldı.")
    for yol in sorted(dizin.glob("*/baglanti.log")) + list(dizin.glob("baglanti.log")):
        for satir in yol.read_text(encoding="utf-8").splitlines():
            print(f"  {satir}")


def gerilemeler(kayit, onceki):
    return sorted(((sure / onceki[ad], ad, sure, onceki[ad])
                   for ad, sure in kayit.sureler.items()
                   if ad not in kayit.hatalar and onceki.get(ad, 0) > 0
                   and sure > 1.5 * onceki[ad]), reverse=True)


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


def goster(kayit, siniflar, butceler, build, adet, kip, duvar, is_sayisi, *,
           makineler=(), tarifler=None, kosum=None, gecmis=None, profiller=None):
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
    makine_kayitlari = [(ad, makine_raporu(ad, dizin, tarifler, kayit)) for ad, dizin in makineler]
    if kosum:
        kosum_olaylari(kosum)
    if en_uzun := en_uzun_kapilar(makine_kayitlari or [("takım", kayit)]):
        print("  En çok bekleten 10 kapı (tarif süresi, konak içindeki başlangıç ve bitiş)")
        for sure, konum, ad, ilk, son in en_uzun:
            print(f"    {bicim(sure)} · {konum} · {bicim(ilk)}–{bicim(son)} · {ad}")
    for konum, ham in makine_kayitlari:
        kimlik = (profiller or {}).get(konum, "yerel")
        if gecmis:
            onceki, = medyanlar(gecmis, [kimlik], tohum=False)
            for oran, ad, sure, taban in gerilemeler(ham, onceki):
                print(f"  ⚠ SÜRE GERİLEMESİ {konum} {ad} {sure:.3f} sn · "
                      f"geçmiş medyan {taban:.3f} sn · {oran:.2f}×")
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
    p.add_argument("--kosum", type=Path)
    p.add_argument("--gecmis", type=Path)
    p.add_argument("--profil", action="append", nargs=2, default=[])
    a = p.parse_args()
    if a.duvar is not None and (not math.isfinite(a.duvar) or a.duvar <= 0):
        p.error("duvar süresi pozitif olmalı")
    try:
        kayit, siniflar = oku(a.zaman)
        makineler = [(ad, Path(dizin)) for ad, dizin in a.makine]
        if a.is_sayisi is None:
            a.is_sayisi = make_is_sayisi(os.environ.get("MAKEFLAGS", ""))
            if a.kip == "yerel" and len(makineler) == 1:
                yol = makineler[0][1] / "kaynaklar.json"
                a.is_sayisi = json.loads(yol.read_text(encoding="utf-8"))["is"]
        if a.is_sayisi < 1:
            raise ValueError("iş sayısı pozitif olmalı")
        tarifler = tarifleri_oku(KOK)
        if a.yerel_kapilar:
            yerel_kapilari_yaz(a.yerel_kapilar, tarifler, kayit)
        gecmis = gecmisi_oku(a.gecmis) if a.gecmis else {}
        kod = goster(kayit, siniflar, butceleri_oku(a.butce), a.build, a.adet, a.kip, a.duvar,
                     a.is_sayisi, makineler=makineler, tarifler=tarifler, kosum=a.kosum,
                     gecmis=gecmis, profiller=dict(a.profil))
        if a.yerel_kapilar and a.gecmis:
            kaydet(a.gecmis, a.yerel_kapilar, {"yerel": "yerel"})
        return kod
    except (OSError, ValueError) as hata:
        p.exit(2, f"Zaman raporu üretilemedi: {hata}\n")


if __name__ == "__main__":
    sys.exit(main())
