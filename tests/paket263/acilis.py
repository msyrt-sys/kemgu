"""Sürüme giren dosyalardan, ağsız ve geçici yazma katmanıyla aç."""
import os
from pathlib import Path
import subprocess
import sys
from time import monotonic

KOK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KOK / "tests/surum143"))
from konuk import konuk


def acilis(dizin):
    for mimari in ("aarch64", "x86_64"):
        bas = monotonic()
        konuk(["./qemu.sh", mimari], dizin, os.environ, [b"echo paket143", b"kapat"])
        print(f"{mimari} · {monotonic() - bas:.1f} sn")
    subprocess.run(["sha256sum", "--strict", "-c", "SHA256SUMS"], cwd=dizin, check=True)


if __name__ == "__main__":
    acilis(KOK / "build/paket263")
