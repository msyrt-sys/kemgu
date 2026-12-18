"""Konuk ondalık yordamını Python'un binary64 ve ondalık kâhiniyle sınar."""

import argparse
import ctypes
from decimal import Decimal, localcontext
import math
from pathlib import Path
import random
import struct
import subprocess

from calisma_dizini import calisma_dizini
from surec_elf import arac


def bit(deger):
    return struct.unpack("<Q", struct.pack("<d", deger))[0]


def deger(ham):
    return struct.unpack("<d", struct.pack("<Q", ham))[0]


def bicim(x):
    # KEMGU'nun konak çalışma zamanı strtod ile 15, 16 ve 17 hanelik %g sınar.
    for n in range(15, 18):
        s = format(x, f".{n}g")
        if bit(float(s)) == bit(x):
            return s
    raise AssertionError(x)


def girdiler():
    rng = random.Random(53)
    sayilar = (
        0, 1, 2, 3, 0x000FFFFFFFFFFFFF, 0x0010000000000000,
        0x3FEFFFFFFFFFFFFF, 0x3FF0000000000000, 0x3FF0000000000001,
        0x7FEFFFFFFFFFFFFE, 0x7FEFFFFFFFFFFFFF,
    )
    for ham in sayilar:
        yield repr(deger(ham))
        yield repr(deger(ham | 1 << 63))
    for _ in range(10000):
        # Her işaret ve üs için aynı dağılım. NaN/sonsuz olmayan bir bit deseni.
        ham = rng.getrandbits(64)
        if (ham >> 52) & 2047 == 2047:
            ham ^= 1 << 52
        yield repr(deger(ham))
    for _ in range(128):
        haneler = "".join(str(rng.randrange(10)) for _ in range(rng.randrange(18, 950)))
        yield f"1.{haneler}e{rng.randrange(-324, 309):+d}"
    with localcontext() as ctx:
        ctx.prec = 1200
        for ham in (0, 1, 2, 0x000FFFFFFFFFFFFF, 0x0010000000000000,
                    0x3FEFFFFFFFFFFFFF, 0x3FF0000000000000, 0x7FEFFFFFFFFFFFFE):
            a, b = (Decimal.from_float(deger(i)) for i in (ham, ham + 1))
            orta = (a + b) / 2
            fark = Decimal("1e-1100")
            for sec in (orta - fark, orta, orta + fark):
                yield str(sec)
                yield str(-sec)
    yield from ("1e10000", "-1e10000", "0.0e-123456", "-1e-10000", "1_234.875_0e+00_0",
                "9.99999999999999999e14", "0.00009999999999999999999")


def kesir_abi(w, kaynak):
    # Yalnız geçerli aritmetik adımları beklenir. Tanı yolu konak sınamasını durdurur.
    tani = w / 'tani.c'
    tani.write_text('void kdl_yazdir_hata(const char *s) { (void)s; }\n'
                    'void sis_cik(long long k) { (void)k; __builtin_trap(); }\n')
    lib = w / 'kesir.so'
    subprocess.run([arac("clang"), "-O2", "-Wall", "-Wextra", "-Werror", "-shared", "-fPIC",
                    "-DKEMGU_ONDALIK_KONAK", kaynak, "test/kullanici/kemgu_kesir_abi.c",
                    tani, "-o", lib], check=True)
    c = ctypes.CDLL(str(lib))
    u = ctypes.c_uint64
    for f in (c.__muldf3, c.__adddf3, c.__subdf3, c.__eqdf2):
        f.argtypes = (u, u)
        f.restype = u
    c.__eqdf2.restype = ctypes.c_int
    for f in (c.__floatdidf, c.__fixdfdi):
        f.argtypes = (u,)
        f.restype = u
    for s in (b'', b'+1', b'0.', b'.2', b'1e', b'1e+z', b'--1', b'nan', b'1_0', None):
        assert not c.kdl_metin_kesirli_gecerli(s)
    for s in (b'-0', b'12.345', b'1E-5', b'-1.2e+23'):
        assert c.kdl_metin_kesirli_gecerli(s)
    rng = random.Random(54)
    for _ in range(4096):
        x = rng.uniform(0.5, 2**24)
        a, b = bit(x), bit(float(int(x)))
        assert c.__fixdfdi(a) == int(x) and c.__floatdidf(int(x)) == b
        assert c.__subdf3(a, b) == bit(x - int(x))
        assert c.__subdf3(0, a) == bit(-x)
        assert c.__adddf3(a, a) == bit(x + x)
        assert c.__muldf3(a, bit(0.5)) == bit(x / 2)
        assert c.__eqdf2(a, b) == (x > int(x))
        assert c.__eqdf2(bit(-x), bit(-float(int(x)))) == -(x > int(x))
    assert c.__eqdf2(bit(-0.0), 0) == 0
    print("KESIR ABI OK 4096 mantis, 14 dizgi", flush=True)


def kos(w, kaynak):
    lib = w / "ondalik.so"
    subprocess.run([arac("clang"), "-O2", "-Wall", "-Wextra", "-Werror", "-shared", "-fPIC",
                    "-DKEMGU_ONDALIK_KONAK", kaynak, "-o", lib], check=True)
    c = ctypes.CDLL(str(lib))
    c.kem_ondalik_bit.argtypes = (ctypes.c_char_p,)
    c.kem_ondalik_bit.restype = ctypes.c_uint64
    c.kem_ondalik_yaz.argtypes = (ctypes.c_uint64, ctypes.POINTER(ctypes.c_char))
    c.kem_ondalik_yaz.restype = None
    c.kem_ondalik_kisa.argtypes = c.kem_ondalik_yaz.argtypes
    c.kem_ondalik_kisa.restype = None
    tampon = ctypes.create_string_buffer(32)
    adet = 0
    for girdi in girdiler():
        x = float(girdi)
        beklenen = bit(x)
        gercek = c.kem_ondalik_bit(girdi.encode("ascii"))
        assert gercek == beklenen, (girdi, hex(beklenen), hex(gercek))
        assert not math.isnan(x) and bit(float(repr(x))) == beklenen
        c.kem_ondalik_yaz(gercek, tampon)
        sonuc = bicim(x).encode("ascii")
        assert tampon.value == sonuc, (girdi, sonuc, tampon.value)
        c.kem_ondalik_kisa(gercek, tampon)
        assert tampon.value == format(x, '.6g').encode('ascii'), (girdi, tampon.value)
        adet += 1
    print(f"ONDALIK OK {adet} örnek, bit ve %g baytları birebir", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--kaynak", type=Path, default=Path("test/kullanici/kemgu_ondalik.c"))
    args = ap.parse_args()
    with calisma_dizini(prefix="d53ondalik-", soket=False) as tmp:
        kos(Path(tmp), args.kaynak)
        kesir_abi(Path(tmp), args.kaynak)
