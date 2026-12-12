"""QEMU kapılarının tahmini konuk belleğini make işlerinden bağımsız ayırır."""
import argparse
from contextlib import contextmanager
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import NamedTemporaryFile
from time import sleep

from bellek import KONAK_YEDEK, IS_YEDEK, tablo_oku
from kilitli import kilit_al


def kapasite(mib, is_sayisi):
    return mib - KONAK_YEDEK - IS_YEDEK * is_sayisi


def havuz_kur(yol, mib):
    if mib < 0:
        raise ValueError("konak ve make işleri için yeterli bellek yok")
    yol.mkdir()
    (yol / "kapasite").write_text(f"{mib}\n", encoding="ascii")
    return yol


def havuz_ortami(yol, kaynaklar):
    mib = kaynaklar["kullanilabilir_mib"]
    if mib is None:
        return {}
    havuz_kur(yol, kapasite(mib, kaynaklar["is"]))
    return {"KEMGU_BELLEK_HAVUZU": str(yol.resolve())}


def kullanilan_bellek(yol):
    """Kilit sahibi ve onu devralan süreçler bitmişse kaydı bırakır."""
    import fcntl

    toplam = 0
    for kayit in yol.glob("*.pay"):
        with kayit.open(encoding="ascii") as f:
            try:
                fcntl.flock(f.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                toplam += int(f.read())
            else:
                kayit.unlink()
    return toplam


@contextmanager
def pay_al(yol, mib):
    import fcntl

    tavan = int((yol / "kapasite").read_text(encoding="ascii"))
    if not 0 < mib <= tavan:
        raise ValueError(f"kapı {mib} MiB gerektiriyor, konuk havuzu {tavan} MiB")
    kilit = yol / "havuz.kilit"
    pay = None
    try:
        while pay is None:
            with kilit_al(kilit):
                if kullanilan_bellek(yol) + mib <= tavan:
                    pay = NamedTemporaryFile(dir=yol, suffix=".pay", mode="w", encoding="ascii", delete=False)
                    fcntl.flock(pay.fileno(), fcntl.LOCK_EX)
                    pay.write(f"{mib}\n")
                    pay.flush()
            if pay is None:
                sleep(.05)
        yield pay
    finally:
        if pay is not None:
            # Devralan bir süreç yaşıyorsa kayıt, kilit açılana kadar hesaba katılır.
            pay.close()


QEMU_ARACLARI = ("qemu-system-x86_64", "qemu-system-aarch64")


def qemu_var(bul=shutil.which):
    """Konakta hiç QEMU yoksa (CI) konuk açılmaz; QEMU kapıları kendini bildirerek atlar."""
    return any(bul(ad) for ad in QEMU_ARACLARI)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("havuz", type=Path)
    p.add_argument("hedef")
    p.add_argument("komut", nargs=argparse.REMAINDER)
    a = p.parse_args()
    env = {**os.environ, "KEMGU_BELLEK_AYRILAN_HEDEF": a.hedef}
    try:
        mib = tablo_oku().get(a.hedef)
        if mib is None or not qemu_var():
            return subprocess.run(a.komut, env=env, close_fds=False, check=False).returncode
        with pay_al(a.havuz, mib) as pay:
            # Kabuk hâlâ çalışıyorsa kabul sarmalayıcısı öldüğünde pay sahibi kalır.
            os.set_inheritable(pay.fileno(), True)
            return subprocess.run(a.komut, env=env, close_fds=False, check=False).returncode
    except (OSError, ValueError) as hata:
        p.exit(1, f"{a.hedef}: QEMU bellek kabul hatası: {hata}\n")


if __name__ == "__main__":
    sys.exit(main())
