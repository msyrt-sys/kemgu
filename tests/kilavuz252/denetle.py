"""Köprüde de her uygulamanın kardeş modülünü çöz."""
from pathlib import Path
import subprocess
import sys

PROGRAMLAR = "tepsi saat kasa pay fis kuyruk teklif mutfak duyuru raf stok tabela".split()


def kaynaklar():
    yollar = {p.stem: p for p in Path("ornekler/kilavuz").glob("*.kem")}
    fark = yollar.keys() ^ {*PROGRAMLAR, "giris"}
    if fark:
        raise ValueError(f"Kılavuz kaynakları farklı {sorted(fark)}")
    return yollar


if __name__ == "__main__":
    for yol in kaynaklar().values():
        subprocess.run([sys.argv[1], "--check", yol], timeout=5, check=True)
    print("Kılavuz tip denetimi geçti, 12 program ve ortak modül")
