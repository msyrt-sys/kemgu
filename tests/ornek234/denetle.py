"""Köprüde her örnek modülünü tek başına da denetle."""
from pathlib import Path
import subprocess
import sys


def denetle(derleyici):
    kaynaklar = sorted(Path("ornekler/atolye").glob("*.kem"))
    if Path("ornekler/atolye/ana.kem") not in kaynaklar:
        raise SystemExit("Atölye girişi bulunamadı")
    for kaynak in [*kaynaklar, "tests/ornek234/birim.kem"]:
        subprocess.run([derleyici, "--check", kaynak], check=True)
    print("Atölye tip denetimi geçti", len(kaynaklar), "kaynak ve birim sınaması")


if __name__ == "__main__":
    denetle(sys.argv[1])
