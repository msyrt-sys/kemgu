"""Geçici üretimi dışarıdan doğrula. Kalıcı sürüm dosyalarını kullanma."""
import os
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


def cekirdek_sec():
    # Karma çekirdekli Linux'ta iki çekirdek derlemesi ve dil derlemesi
    # aynı anda ilerler. Dışarıdan verilen işlemci kümesini genişletme.
    try:
        izinli = os.sched_getaffinity(0)
        kapasiteler = {i: int(Path(f"/sys/devices/system/cpu/cpu{i}/cpu_capacity")
                              .read_text(encoding="ascii")) for i in izinli}
        tepe = max(kapasiteler.values())
        hizli = {i for i, k in kapasiteler.items() if k * 10 >= tepe * 9}
        if 3 <= len(hizli) < len(izinli):
            os.sched_setaffinity(0, hizli)
            print("Paket derlemesi için işlemciler", sorted(hizli), flush=True)
    except (AttributeError, OSError, ValueError):
        # Kapasite bilgisi veya seçim izni yoksa konak zamanlayıcısı seçer.
        return


def kapi():
    bas = monotonic()
    cekirdek_sec()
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
