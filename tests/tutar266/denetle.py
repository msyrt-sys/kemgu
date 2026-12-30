"""Köprüde özgün yollarıyla tüm günlük araçları ve sözleşme örneğini denetle."""
import subprocess
import sys

from gunluk import kaynaklar


if __name__ == "__main__":
    yollar = kaynaklar()
    for yol in yollar:
        subprocess.run([sys.argv[1], "--check", yol], check=True, timeout=8)
    print(f"TUTAR266 tip denetimi geçti, {len(yollar)} kaynak")
