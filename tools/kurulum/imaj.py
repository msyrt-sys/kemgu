"""Çapraz Linux arşivini ve KEMGU-OS açılış dosyalarını birlikte üret."""
from concurrent.futures import ThreadPoolExecutor
import fcntl
from hashlib import file_digest
import os
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
from capraz import AD, KOK, uret
from derle import derle
from tarama import tara

ARSIV = AD + ".tar.gz"
IMAJLAR = {"kem_os_usb.img": "usb/kem_os_usb.img", "arm/kem_os.img": "arm/kem_os.img",
           "arm/veri.img": "arm/veri.img"}
EKLER = ("qemu.sh", "USB.md")
UYELER = sorted([ARSIV, *IMAJLAR, *EKLER])
CIKTI = KOK / "build/paket263"


def ozetler(dizin):
    satirlar = []
    for ad in UYELER:
        yol = dizin / ad
        if yol.resolve() != yol or not yol.is_file() or not yol.stat().st_size:
            raise ValueError(f"Eksik, boş veya bağlı üye: {ad}")
        with yol.open("rb") as f:
            satirlar.append(f'{file_digest(f, "sha256").hexdigest()}  {ad}\n')
    return "".join(satirlar).encode()


def imajlar(hedef):
    with TemporaryDirectory(dir=KOK / "build") as td:
        ara = Path(td)
        derle(ara, yalniz_imaj=True)
        (hedef / "arm").mkdir()
        for ad, kaynak in IMAJLAR.items():
            yol = ara / "build" / kaynak
            tara(ad, yol.read_bytes())
            shutil.move(yol, hedef / ad)
            (hedef / ad).chmod(0o644)
    for ad in EKLER:
        shutil.copyfile(KOK / "tools/surum" / ad, hedef / ad)
        (hedef / ad).chmod(0o755 if ad == "qemu.sh" else 0o644)


def hazirla(hedef):
    # İki iş ayrı dizinlerde çalışır. Konak derleyicisi make önkoşuludur.
    with ThreadPoolExecutor(max_workers=1) as havuz:
        arsiv = havuz.submit(uret, hedef)
        imajlar(hedef)
        arsiv.result()
    (hedef / "SHA256SUMS").write_bytes(ozetler(hedef))


def paketle():
    # Yarım üretimi geçerli paket gibi gösterme. Liste en son taşınır.
    with TemporaryDirectory(dir=KOK / "build") as td:
        ara = Path(td)
        hazirla(ara)
        with (KOK / "build/paket263.lock").open("ab") as kilit:
            fcntl.flock(kilit, fcntl.LOCK_EX)
            if CIKTI.is_symlink() or (CIKTI / "arm").is_symlink():
                raise ValueError("Çıktı dizini bağ olamaz")
            (CIKTI / "arm").mkdir(parents=True, exist_ok=True)
            (CIKTI / "SHA256SUMS").unlink(missing_ok=True)
            for ad in [*UYELER, "SHA256SUMS"]:
                os.replace(ara / ad, CIKTI / ad)
    print(CIKTI)


if __name__ == "__main__":
    paketle()
