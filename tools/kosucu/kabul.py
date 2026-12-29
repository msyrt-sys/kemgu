"""Kapının CPU ağırlığını ve konuk belleğini tek işlemde ayırır."""
import math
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


AGIRLIK = Path(__file__).resolve().parents[2] / "test/olcum/agirlik182.tsv"
TOPLAM = 12


def agirliklar(yol=AGIRLIK):
    sonuc = {}
    for no, satir in enumerate(yol.read_text(encoding="utf-8").splitlines(), 1):
        if not satir or satir.startswith("#"):
            continue
        ad, pay, ek, sure = satir.split("\t")
        pay, ek, sure = int(pay), int(ek), float(sure)
        if (not ad.isidentifier() or ad in sonuc or not 1 <= pay <= TOPLAM or ek < 0
                or not math.isfinite(sure) or sure < 0):
            raise ValueError(f"{yol}:{no} geçersiz kapı ağırlığı")
        sonuc[ad] = pay, ek, sure
    if not sonuc:
        raise ValueError("Ağırlık tablosu boş")
    return sonuc


def istek(ad, plan, bellek):
    # Diğer QEMU tarifleri bir pay, konak derlemeleri iki pay alır.
    pay, ek, _ = plan.get(ad, (1 if ad in bellek else 2, 0, 0))
    # Bekleyen iş yuvası QEMU veya derleyici çalıştırmaz. Konak yedeğini
    # yalnız kabul edilen tarife, konuk payıyla birlikte yükle.
    return pay, IS_YEDEK + bellek.get(ad, 0) + ek


def kapasite(mib, is_sayisi):
    return mib - KONAK_YEDEK - IS_YEDEK * is_sayisi


def havuz_kur(yol, mib):
    if mib < 0:
        raise ValueError("konak ve make işleri için yeterli bellek yok")
    yol.mkdir()
    (yol / "kapasite").write_text(f"{mib}\n", encoding="ascii")
    return yol


def havuz_ortami(yol, kaynaklar, *, agirlikli=False):
    mib = kaynaklar["kullanilabilir_mib"]
    if mib is None:
        return {}
    if agirlikli:
        havuz_kur(yol, kapasite(mib, 0))
        return {"KEMGU_BELLEK_HAVUZU": str(yol.resolve()), "KEMGU_AGIRLIK182": "1"}
    havuz_kur(yol, kapasite(mib, kaynaklar["is"]))
    return {"KEMGU_BELLEK_HAVUZU": str(yol.resolve())}


def kullanilan(yol):
    """Kilit sahibi ve onu devralan süreçler bitmişse kaydı bırakır."""
    import fcntl

    toplam = agirlik = 0
    for kayit in yol.glob("*.pay"):
        with kayit.open(encoding="ascii") as f:
            try:
                fcntl.flock(f.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                mib, pay = map(int, f.read().split())
                toplam += mib
                agirlik += pay
            else:
                kayit.unlink()
    return toplam, agirlik


@contextmanager
def pay_al(yol, mib, agirlik=0):
    import fcntl

    tavan = int((yol / "kapasite").read_text(encoding="ascii"))
    if not 0 <= agirlik <= TOPLAM:
        raise ValueError(f"geçersiz CPU ağırlığı {agirlik}")
    if not 0 <= mib <= tavan or not (mib or agirlik):
        raise ValueError(f"kapı {mib} MiB gerektiriyor, konuk havuzu {tavan} MiB")
    kilit = yol / "havuz.kilit"
    pay = None
    try:
        while pay is None:
            with kilit_al(kilit):
                dolu, yuk = kullanilan(yol)
                if dolu + mib <= tavan and yuk + agirlik <= TOPLAM:
                    pay = NamedTemporaryFile(dir=yol, suffix=".pay", mode="w", encoding="ascii", delete=False)
                    fcntl.flock(pay.fileno(), fcntl.LOCK_EX)
                    pay.write(f"{mib} {agirlik}\n")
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
        bellek = tablo_oku() if qemu_var() else {}
        if os.getenv("KEMGU_AGIRLIK182"):
            agirlik, mib = istek(a.hedef, agirliklar(), bellek)
        else:
            agirlik, mib = 0, bellek.get(a.hedef, 0)
        if not (agirlik or mib):
            return subprocess.run(a.komut, env=env, close_fds=False, check=False).returncode
        with pay_al(a.havuz, mib, agirlik) as pay:
            # Kabuk hâlâ çalışıyorsa kabul sarmalayıcısı öldüğünde pay sahibi kalır.
            os.set_inheritable(pay.fileno(), True)
            return subprocess.run(a.komut, env=env, close_fds=False, check=False).returncode
    except (OSError, ValueError) as hata:
        p.exit(1, f"{a.hedef}: kaynak kabul hatası: {hata}\n")


if __name__ == "__main__":
    sys.exit(main())
