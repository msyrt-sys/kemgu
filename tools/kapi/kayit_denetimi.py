#!/usr/bin/env python3
"""G2/G3. Kök ve sürücü make veritabanlarını ayrı ayrı gez.

Kamuya açık calistir_* ve dalgaNN-* adları üç takımdan birine veya
ölçülmüş bir istisnaya ait olmalı. Yeni tarifi .PHONY listesine yazmayı
unutmak da denetimi atlatmamalı. Seçici geniş kapıları ayrıca kaynak grafiğinden çıkarabilir.
"""
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from make_tarifleri import onkosul_agaci, tarifleri_ayir, veritabani_oku  # noqa: E402

TAKIMLAR = ("test_tumu", "test_surucu_genis", "test_dayaniklilik")
KOK = Path(__file__).resolve().parents[2]
LISTE = KOK / "test/olcum/kapi_disarida.tsv"
SURUCU_MK = "tests/drivers/Makefile.drivers"
ALT_MAKE = re.compile(r"""["']?\$\(MAKE\)["']?\s+([^;&|\n]*)""")
# Ortamdan bağımsız okuma (yuzey_haritasi ile aynı; QEMU/OVMF'ye bağlı önkoşul sabitlenir).
os.environ.setdefault("KEMGU_TARIF_EK", "PAKET_DEPOSU_ON=kem_os_paket_deposu")


def phony_hedefleri(veritabani):
    sonuc = set()
    for blok in veritabani.partition("# Files\n")[2].split("\n\n"):
        if re.search(r"^#\s+Phony target", blok, re.M):
            m = re.search(r"^([^#\s:]+):(?![=:])", blok, re.M)
            if m:
                sonuc.add(m[1])
    if not sonuc:
        raise SystemExit("🔴 make veritabanında hiç .PHONY hedefi okunamadı (ayrıştırıcı bozuk?)")
    return sonuc


def alt_make_ulasimi(kok_tarifler, surucu_tarifler, hedef="test_tumu"):
    """Hedeften önkoşul ve alt make çağrılarıyla gerçekten koşan adlar.

    İki veritabanı ayrı gezilir: köke dahil edilmeyen bir sürücü mk'sindeki `test_tumu: X` satırı birleşik
    okumada X'i takımda gösterir, oysa `make test_tumu` onu koşmaz.
    """
    bekleyen = [(hedef, False)]
    gorulen = set()
    while bekleyen:
        ad, surucu = dugum = bekleyen.pop()
        tarifler = surucu_tarifler if surucu else kok_tarifler
        if dugum in gorulen or ad not in tarifler:
            continue
        gorulen.add(dugum)
        bekleyen.extend((on, surucu) for on in tarifler[ad].onkosullar)
        for cagri in ALT_MAKE.findall(tarifler[ad].komut.replace("\\\n", " ")):
            sozcukler = cagri.replace("$@", ad).split()
            bekleyen.extend((s, SURUCU_MK in sozcukler) for s in sozcukler)
    return {ad for ad, _ in gorulen}


def dalga(ad):
    return re.fullmatch(r"dalga[0-9]+-\S+", ad) is not None


def kapi(ad):
    return ad.startswith("calistir_") or dalga(ad)


def takimlar(kok, surucu):
    return {ad: alt_make_ulasimi(kok, surucu, ad) for ad in TAKIMLAR}


def genis_hedefleri(kok, surucu):
    # Üç şemsiye alt hedefleri bir daha çalıştırır. Kısa ve uzun takımın
    # ortak önkoşulları ayrı bir geniş sınama değildir.
    tum, genis, uzun = takimlar(kok, surucu).values()
    return {k for k in genis - tum - uzun if dalga(k) or (
        k in kok and k.startswith("calistir_") and not k.startswith("calistir_surucu84_"))}


def surucu_disarida(kok_tarifler, surucu_tarifler):
    kosan = set().union(*takimlar(kok_tarifler, surucu_tarifler).values())
    return sorted(k for k in surucu_tarifler if kapi(k) and k not in kok_tarifler and k not in kosan)


def disarida_oku():
    desenler = {}
    for no, satir in enumerate(LISTE.read_text(encoding="utf-8").splitlines(), 1):
        if not satir.strip() or satir.startswith("#"):
            continue
        desen, ayir, gerekce = satir.partition("\t")
        if (not ayir or not gerekce.strip() or desen in desenler
                or any(c in desen for c in "*?[]")
                or not (re.fullmatch(r"calistir_\w+", desen) or dalga(desen))):
            raise SystemExit(f"🔴 {LISTE.relative_to(KOK)}:{no} geçersiz satır (desen<TAB>gerekçe)")
        desenler[desen] = gerekce.strip()
    return desenler


def main():
    from kapi_haritasi import harita_oku
    from kapi_secici import kurallari_oku
    kurallar = kurallari_oku(harita_oku())
    veritabani = veritabani_oku(KOK, "Makefile")
    tarifler = tarifleri_ayir(veritabani)
    phony = phony_hedefleri(veritabani)
    birlesik = veritabani_oku(KOK, "Makefile", SURUCU_MK)
    surucu = tarifleri_ayir(birlesik)
    if len(surucu) <= len(tarifler):
        raise SystemExit(f"🔴 {SURUCU_MK} hedefleri okunamadı")
    tumu = {k for k in onkosul_agaci(tarifler, "test_tumu") if k.startswith("calistir_")}
    desenler = disarida_oku()
    # Yalnız seçiciye bağlı her hedef tarifli, kayıtlı, gerekçeli ve .PHONY olmalı.
    ek = set(tarifler["kapi_secili_ek"].onkosullar) if "kapi_secili_ek" in tarifler else set()
    secilen = set().union(*kurallar.values())
    for ad in ek:
        if (ad not in secilen or ad not in desenler or ad not in phony
                or ad not in tarifler or not tarifler[ad].komut or ad in tumu):
            raise SystemExit(f"Geçersiz seçici ek kapısı: {ad}")
    eksik = secilen - tumu - ek - {"test_tumu"}
    if eksik:
        raise SystemExit(f"Haritada takım dışı kapılar: {sorted(eksik)}")
    gruplar = takimlar(tarifler, surucu)
    tum, genis, uzun = (gruplar[k] for k in TAKIMLAR)
    erisilen = tum | genis | uzun
    kayit = {k for k in surucu.keys() | tarifler.keys() if kapi(k)}
    istisna = desenler.keys()
    hatalar = []

    def denetle(adlar, neden):
        hatalar.extend(f"{k} — {neden}" for k in sorted(adlar))

    denetle(set(TAKIMLAR) - phony, "kök hedefi eksik veya .PHONY değil")
    for ad, grup in gruplar.items():
        if not grup & kayit:
            hatalar.append(f"{ad} — boş takım")
        denetle((grup & set(TAKIMLAR)) - {ad}, f"{ad} başka takımı çağırıyor")
    # Derleyici ve ortak imajlar aynı önkoşulu kullanabilir. Şemsiye
    # ve sürücü deneylerini yanlış takıma bağlamak ise hatadır.
    ortak = {"calistir_kem_os_arm", "calistir_kripto_check", "calistir_smp_queue_test_arm",
             "calistir_stdlib_check", "calistir_uretilenler"}
    denetle((kayit - ortak) & ((tum & genis) | (tum & uzun) | (genis & uzun)), "birden çok takımda")
    denetle({"calistir_surucu84_uzun"} - uzun, "dayanıklılık takımında yok")
    denetle({"calistir_surucu84_" + ad for ad in ("temel", "masa", "uygulama")} - genis,
            "geniş sürücü takımında yok")
    denetle((kayit & erisilen & tarifler.keys()) - phony, "kökte .PHONY değil")
    denetle((kayit & erisilen) - phony_hedefleri(birlesik), "sürücü yapımında .PHONY değil")
    denetle({k for k in kayit if k not in surucu or not (surucu[k].komut or surucu[k].onkosullar)},
            "tarif veya önkoşul yok")
    denetle(kayit - erisilen - istisna, f"üç takımda da YOK ve {LISTE.relative_to(KOK)} içinde gerekçesiz")
    denetle(istisna - (kayit - erisilen), "BAYAT istisna")
    if hatalar:
        print("\n".join("  🔴 " + h for h in hatalar))
        return 1
    for ad, grup in gruplar.items():
        print(f"{ad}: {len(grup & kayit)} kapı, {sum(map(dalga, grup))} dalga hedefi")
    print(f"Kapı kayıt denetimi geçti. {len(kayit)} farklı kapı, {len(istisna)} gerekçeli istisna.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
