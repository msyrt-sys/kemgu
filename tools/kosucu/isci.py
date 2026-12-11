"""Eşitlenen kaynağı doğrular ve yalnız atanmış GNU make kapılarını koşar."""
import argparse
import json
import os
from pathlib import Path
import sys

from bellek import konak, sec, tablo_oku
from paket import dogrula
from takim import KOK, agac, isci, tarifleri_oku


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cikti", type=Path)
    p.add_argument("kaynak", type=json.loads)
    p.add_argument("--en-cok", type=int)
    p.add_argument("--bellek-bolen", type=int, default=1)
    p.add_argument("--arm-tcg", action="store_true")
    p.add_argument("--tcg", action="store_true")
    p.add_argument("kapilar", nargs="+")
    a = p.parse_args()
    try:
        a.cikti.mkdir(parents=True, exist_ok=True)
        dogrula(KOK, a.kaynak)
        cpu, mem = konak()
        if a.bellek_bolen < 1:
            raise ValueError("bellek böleni pozitif olmalı")
        mem //= a.bellek_bolen
        tablo = tablo_oku()
        kapilar = agac(tarifleri_oku(KOK), a.kapilar)
        misafirler = [tablo[k] for k in kapilar if k in tablo]
        paralel = sec(cpu, mem, misafirler, a.en_cok)
        bilgi = {"cpu": cpu, "kullanilabilir_mib": mem, "is": paralel,
                 "bir_kapi_azami_konuk_mib": max(misafirler, default=0)}
        (a.cikti / "kaynaklar.json").write_text(json.dumps(bilgi) + "\n", encoding="utf-8")
        if a.arm_tcg:
            os.environ["KEMGU_ARM_HIZ"] = "tcg"
        if a.tcg:
            os.environ["KEMGU_HIZLANDIRICI"] = "tcg"
        return isci(KOK, a.cikti, a.kapilar, paralel)
    except (OSError, ValueError, StopIteration) as hata:
        p.exit(1, f"Koşucu işçisi kırmızı: {hata}\n")


if __name__ == "__main__":
    sys.exit(main())
