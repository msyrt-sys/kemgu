"""Kök tarifleri ile sürücü alt yapımını ayrı ayrı oku."""
from functools import lru_cache
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"kapi"))
from kayit_denetimi import KOK, SURUCU_MK, takimlar
from make_tarifleri import tarifleri_ayir, veritabani_oku


@lru_cache(None)
def kok_verisi():
    return veritabani_oku(KOK, "Makefile")


@lru_cache(None)
def alt_tarifler():
    return tarifleri_ayir(veritabani_oku(KOK, "Makefile", SURUCU_MK))


@lru_cache(None)
def veriler():
    veri = kok_verisi()
    ana = tarifleri_ayir(veri)
    alt = alt_tarifler()
    gruplar = dict(re.findall(r"^D84_(TEMEL|MASA|UYGULAMA|BIRIM) := (.*)$", veri, re.M))
    if len(gruplar) != 4:
        raise ValueError("D84 grupları eksik")
    genis = {ad: grup for grup, satir in gruplar.items() for ad in satir.split()}
    genis.update({ad: "EK" for ad in ana["test_surucu_genis"].onkosullar if ad != "build"})
    tum, buyuk, uzun = takimlar(ana, alt).values()
    # D84_KISA şemsiyeleri alt make ile grupları çalıştırır. Ortak
    # önkoşulları da kaydet, grubun tamamını ikinci kez ölçme.
    for ad in buyuk:
        if ad.startswith("calistir_") and not ad.startswith("calistir_surucu84_"):
            genis.setdefault(ad, "ÖNKOŞUL")
    return genis, (tum, buyuk | set(genis), uzun)


def takim(kapi):
    _, kumeler = veriler()
    return "+".join(ad for ad, k in zip(("tam", "geniş", "dayanıklılık"), kumeler) if kapi in k) or "dışarıda"
