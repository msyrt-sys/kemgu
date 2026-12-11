"""Konak kaynaklarını ve kapıların konuk belleği tavanlarını okur."""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "kapi"))
from make_tarifleri import tarifleri_oku
from siniflar import KOK, dogrula
from kaynak import konak

TABLO = Path(__file__).with_name("bellek.tsv")
KONAK_YEDEK = 2048
IS_YEDEK = 1024


def tablo_oku(yol=TABLO):
    sonuc = {}
    for no, satir in enumerate(yol.read_text(encoding="utf-8").splitlines(), 1):
        if not satir or satir.startswith("#"):
            continue
        ad, mib, konuk = satir.split("\t")
        mib, konuk = int(mib), int(konuk)
        if ad in sonuc or not ad.startswith("calistir_") or mib <= 0 or konuk <= 0:
            raise ValueError(f"{yol}:{no}: geçersiz bellek satırı")
        sonuc[ad] = mib * konuk
    return sonuc


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--olc", action="store_true")
    a = p.parse_args()
    if a.olc:
        cpu, mem = konak()
        print(json.dumps({"cpu": cpu, "kullanilabilir_mib": mem}))
        return
    siniflar = dogrula(tarifleri_oku(KOK))
    qemu = {k for k, s in siniflar.items() if s in ("x86-qemu", "arm-qemu")}
    # ARM ve x86 konuklarını birlikte açan karma kapı.
    qemu.add("calistir_bm_x86_ag_iki")
    mevcut = tablo_oku().keys()
    if mevcut != qemu:
        p.exit(1, f"QEMU bellek tablosu: eksik={sorted(qemu - mevcut)}, fazla={sorted(mevcut - qemu)}\n")
    print(f"QEMU BELLEK TABLOSU OK: {len(mevcut)} kapı")


if __name__ == "__main__":
    main()
