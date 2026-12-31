"""Köprüde başlangıç ve çözümleri kendi yollarında da denetle."""
from pathlib import Path
import subprocess
import sys


def denetle(derleyici):
    yollar = set(Path("ornekler/tur").glob("*.kem"))
    beklenen = {Path(f"ornekler/tur/{i:02}-{ad}.kem")
                for i in range(1, 26) for ad in ("basla", "cozum")}
    if yollar != beklenen:
        raise ValueError(("Tur kaynakları farklı", sorted(yollar ^ beklenen)))
    for yol in sorted(yollar):
        subprocess.run([derleyici, "--check", yol], check=True, timeout=5)
    print("TUR291 tip denetimi geçti", len(yollar), "kaynak")


if __name__ == "__main__":
    denetle(sys.argv[1])
