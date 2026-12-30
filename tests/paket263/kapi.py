"""Geçici üretimi dışarıdan doğrula. Kalıcı sürüm dosyalarını kullanma."""
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import monotonic

KOK = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(KOK / "tools/kurulum"), str(KOK / "tests/paket263")]
from imaj import ARSIV, hazirla
from linux import dene
from acilis import acilis
from boz import bozmalar
from denetle import denetle


def kapi():
    bas = monotonic()
    with TemporaryDirectory(dir=KOK / "build") as td:
        dizin = Path(td)
        hazirla(dizin)
        subprocess.run(["sha256sum", "--strict", "-c", "SHA256SUMS"], cwd=dizin, check=True)
        denetle(dizin)
        bozmalar(dizin)
        dene(dizin / ARSIV, dizin)
        acilis(dizin)
    print(f"PAKET263 OK · {monotonic() - bas:.1f} sn")


if __name__ == "__main__":
    kapi()
