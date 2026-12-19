"""Belirtilen yeni dizine KGDEFTER1 çifti yazar. Aygıt aramaz."""
import argparse
import os
from pathlib import Path
import struct
import zlib


def baslik(kimlik, rol, boy):
    b = bytearray(512)
    struct.pack_into("<9sBBx16sIIIII", b, 0, b"KGDEFTER1", 1, rol, kimlik, boy,
                     512, 512 + boy // 2, 0, 0)
    struct.pack_into("<I", b, 508, zlib.crc32(b[:508]))
    return b


def yeni(yol):
    return os.fdopen(os.open(yol, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "wb")


def uret(dizin, mib):
    if not 1 <= mib <= 63:
        raise ValueError("Defter boyutu 1..63 MiB")
    # Yarım kalan bir çiftin üzerine yazmak ya da eski bir imleci sıfırlamak yasak.
    dizin.mkdir(mode=0o700)
    kimlik = os.urandom(16)
    with yeni(dizin / "A.kgd") as a, yeni(dizin / "B.kgd") as b:
        for rol, f in enumerate((a, b)):
            f.write(baslik(kimlik, rol, mib << 20))
        for _ in range(mib * 16):
            parca = os.urandom(65536)
            a.write(parca)
            b.write(parca)
        for f in (a, b):
            f.flush()
            os.fsync(f.fileno())
    for p in (dizin, dizin.parent):
        fd = os.open(p, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("dizin", type=Path, help="Henüz var olmayan hedef dizin")
    p.add_argument("mib", type=int, help="İki yön toplamı, MiB")
    a = p.parse_args()
    uret(a.dizin, a.mib)
    print("KGDEFTER1 çifti yazıldı")
