"""Depo dışı koşucu ayarından ölçümlü takım kipini seçer."""

import argparse
import os
from pathlib import Path
import re
import subprocess
import sys


def kosucu_ayari(ortam):
    if acik := ortam.get("KEMGU_HIZLI_KOSUCU", "").strip():
        return acik
    dizin = Path(ortam.get("XDG_CONFIG_HOME", ""))
    if not dizin.is_absolute():
        dizin = Path.home() / ".config"
    yol = dizin / "kemgu/kosucu"
    try:
        satirlar = yol.read_text(encoding="utf-8").splitlines()
    except FileNotFoundError:
        return "yerel"
    adresler = [s for satir in satirlar if (s := satir.strip()) and not s.startswith("#")]
    if len(adresler) > 1:
        raise ValueError(f"{yol} bir adres satırı içermeli")
    return adresler[0] if adresler else "yerel"


def takim_komutu(make, is_sayisi, ortam):
    if (kosucu := kosucu_ayari(ortam)) != "yerel":
        takim = Path(__file__).with_name("takim.py")
        return [sys.executable, str(takim), f"--kosucu={kosucu}", "--is", str(is_sayisi)]
    komut = [make, "--no-print-directory"]
    if not re.search(r"(?:^|\s)-j(?:\d+)?(?:\s|$)", ortam.get("MAKEFLAGS", "")):
        komut.extend((f"-j{is_sayisi}", "--output-sync=target"))
    # Dış hedef ölçüm kilidini aldı. Yerel iç hedef aynı kilidi yeniden almaz.
    return [*komut, "_test_tumu_olcum"]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("make")
    p.add_argument("is_sayisi", type=int)
    a = p.parse_args()
    if a.is_sayisi < 1:
        p.error("yerel iş sayısı pozitif olmalı")
    try:
        komut = takim_komutu(a.make, a.is_sayisi, os.environ)
        return subprocess.run(komut, close_fds=False, check=False).returncode
    except (OSError, ValueError) as hata:
        p.exit(2, f"Hızlı takım başlatılamadı: {hata}\n")


if __name__ == "__main__":
    raise SystemExit(main())
