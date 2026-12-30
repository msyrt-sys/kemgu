"""Önbelleksiz iki bağımsız üretimin tüm baytlarını karşılaştır."""
from filecmp import cmp
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

KOK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KOK / "tools/kurulum"))
from imaj import UYELER, hazirla


def karsilastir(bir, iki):
    for ad in [*UYELER, "SHA256SUMS"]:
        if not cmp(bir / ad, iki / ad, shallow=False):
            raise ValueError("Farklı üretim: " + ad)


if __name__ == "__main__":
    with TemporaryDirectory(dir=KOK / "build") as a, TemporaryDirectory(dir=KOK / "build") as b:
        bir, iki = Path(a), Path(b)
        for dizin in (bir, iki):
            hazirla(dizin)
            subprocess.run(["sha256sum", "--strict", "-c", "SHA256SUMS"], cwd=dizin, check=True)
        karsilastir(bir, iki)
        with (iki / "arm/veri.img").open("r+b") as f:
            ilk = f.read(1)[0]
            f.seek(0)
            f.write(bytes([ilk ^ 1]))
        try:
            karsilastir(bir, iki)
        except ValueError as hata:
            if str(hata) != "Farklı üretim: arm/veri.img":
                raise
        else:
            raise ValueError("Disk değişikliği görülmedi")
        print("Yineleme OK · iki üretim aynı · değişen disk reddedildi")
