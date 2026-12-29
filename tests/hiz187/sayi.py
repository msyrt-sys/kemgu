"""Tüm ikili üsler, her iki işaret, komşu değerler ve sabit tohumlu örneklem."""
from decimal import Decimal
from pathlib import Path
import random
import struct
import subprocess as sp
import tempfile

from ortak import derle


def ornekler(n):
    r = random.Random(187)
    for tur, gen, bit in (("f", 8, 23), ("d", 11, 52)):
        for e in range((1 << gen) - 1):
            for m in (0, 1, 2, (1 << bit) - 1, (1 << bit) - 2,
                      *(r.getrandbits(bit) for _ in range(n))):
                for isaret in (0, 1):
                    ham = (isaret << (gen + bit)) | (e << bit) | m
                    x, = struct.unpack(">" + tur, ham.to_bytes((gen + bit + 1) // 8, "big"))
                    yield tur, x


def kisa32(x):
    # Doğru yuvarlanan en yakın ondalık ve iki komşusunu dene.
    # İkinin kuvvetlerinde iki orta nokta eşit uzaklıkta değildir.
    if not x:
        return Decimal(repr(x))
    x = abs(x)
    hedef = struct.pack(">f", x)
    for n in range(1, 10):
        z = Decimal(format(x, f".{n-1}e"))
        bir = Decimal(1).scaleb(z.as_tuple().exponent)
        for y in (z, z + bir, z - bir):
            try:
                if struct.pack(">f", float(y)) == hedef:
                    return y
            except OverflowError:
                pass
    raise ValueError(x)


def sinama(d, n=2, say=False, boz=None):
    exe = derle(d, "kesir", say=say, boz=boz)
    ornek = list(ornekler(n))
    veri = "".join(tur + x.hex() + "\n" for tur, x in ornek)
    p = sp.run([exe, "say" if say else "tum"], input=veri, encoding="utf-8", stdout=sp.PIPE, stderr=sp.PIPE,
               errors="replace", timeout=30)
    if p.returncode:
        raise ValueError((p.returncode, p.stderr))
    for (tur, x), s in zip(ornek, p.stdout.splitlines(), strict=True):
        bekle = kisa32(x) if tur == "f" else Decimal(repr(abs(x)))
        if abs(Decimal(s)) != bekle:
            raise ValueError((tur, x, x.hex(), s, bekle))
    if not say:
        print("Kesir ve JSON", len(ornek), "sayı birebir")
        return
    adet = list(map(int, p.stderr.split()))
    print("Kesir", len(ornek), "aralık, yerleşik, tam çarpım, üst basamaklar", adet[8:12])
    return adet


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(dir="build") as td:
        sinama(Path(td), 20)
