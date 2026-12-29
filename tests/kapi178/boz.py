"""Yalnız bellekte tek kuralı boz. Hata atan veya atlanan test kanıt sayılmaz."""

from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kapi import Harita, Secim
import kapi_haritasi
import kapi_secici


def kirmizi(ad, sinama, degisiklik):
    sonuc = unittest.TestResult()
    with degisiklik:
        sinama.run(sonuc)
    if sonuc.testsRun != 1 or sonuc.errors or sonuc.skipped or len(sonuc.failures) != 1:
        raise RuntimeError(f"{ad} beklenen biçimde yakalanmadı: {sonuc} {sonuc.errors}")
    print(f"KIRMIZI {ad} → {sinama.id()}")


def main():
    tum = kapi_haritasi.tutan_desenler

    def ilk(kurallar, yol):
        tutan = list(tum(kurallar, yol))
        normal = [d for d in tutan if not d.startswith("+")]
        return normal[:1] + [d for d in tutan if d.startswith("+")]

    def eksiz(kurallar, yol):
        return [d for d in tum(kurallar, yol) if not d.startswith("+")]

    kirmizi("ilk normal kazanır", Secim("test_sira"),
            patch.object(kapi_haritasi, "tutan_desenler", ilk))
    kirmizi("ek kayıp", Secim("test_bayat"),
            patch.object(kapi_haritasi, "tutan_desenler", eksiz))
    kirmizi("tam takım yedeği yok", Secim("test_tam"),
            patch.object(kapi_secici, "TAM", frozenset()))
    kirmizi("her satır canlı", Harita("test_olu"),
            patch.object(kapi_haritasi, "tutan_desenler", lambda kurallar, yol: kurallar))


if __name__ == "__main__":
    main()
