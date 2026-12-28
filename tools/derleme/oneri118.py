"""İki derleyicinin --check sonuçlarını karşılaştırır. Depo kökünden çalıştırın."""

import argparse
import difflib
import re
import subprocess
from collections import Counter
from pathlib import Path

KOKLER = ("test/cg_korpus", "test/check_korpus", "test/moduller",
          "test/ornekler", "stdlib", "kütüphane")


def denetle(derleyici, yol):
    sonuc = subprocess.run([derleyici, "--check", yol], capture_output=True, timeout=60)
    if sonuc.returncode not in (0, 1) or not (sonuc.stdout or sonuc.stderr):
        raise RuntimeError(f"{derleyici} {yol}: {sonuc.returncode} {sonuc.stderr!r}")
    return sonuc.returncode, sonuc.stdout, sonuc.stderr


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("eski")
    p.add_argument("yeni")
    p.add_argument("yollar", nargs="*", type=Path, help="Dosya veya dizinler")
    a = p.parse_args()
    dosyalar = set()
    for yol in a.yollar or map(Path, KOKLER):
        grup = [yol] if yol.is_file() else list(yol.rglob("*.kem"))
        if not grup:
            p.error(f"Kaynak yok: {yol}")
        dosyalar.update(grup)

    korunan = Counter()
    fark = kabul = 0
    for yol in sorted(dosyalar):
        once = denetle(a.eski, yol)
        sonra = denetle(a.yeni, yol)
        kodlar = set(re.findall(rb"hata\[(G006|L002|T008)\]", once[1] + once[2]))
        korunan.update(k.decode() for k in kodlar)
        if kodlar and once[0] and not sonra[0]:
            print(f"KORUNAN RET KAYBI: {yol}")
            kabul += 1
        if once != sonra:
            fark += 1
            print(f"{yol}: rc {once[0]} → {sonra[0]}")
            for ad, sol, sag in zip(("stdout", "stderr"), once[1:], sonra[1:]):
                for satir in difflib.diff_bytes(
                    difflib.unified_diff, sol.splitlines(True), sag.splitlines(True),
                    f"{a.eski}/{ad}".encode(), f"{a.yeni}/{ad}".encode()
                ):
                    print(satir.decode("utf-8", "backslashreplace").rstrip("\n"))
    print(f"{len(dosyalar)} dosya, {fark} fark, {dict(korunan)}, {kabul} korunan ret kaybı")
    return int(bool(fark))


if __name__ == "__main__":
    raise SystemExit(main())
