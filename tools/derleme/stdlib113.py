"""Aynı ikilide taban gövdeleri ve yeni gövdeler. Süre eşik değildir."""

import random
from pathlib import Path
from tempfile import TemporaryDirectory

from dilsinama110_ortak import derle, karsilastir, kos, oku

KOK = Path("test/stdlib/dalga113")


def kaynak():
    metin = oku("stdlib/metin.kem")
    dosya = oku("stdlib/dosya.kem")
    json = oku("stdlib/json.kem")
    # İki modülün yaz adı çakışır. JSON'un yalnız dizgi kaçışını al.
    return "\n".join([metin, dosya, json[json.index("genel işlev tirnak("):json.index("genel işlev yaz(")],
                      oku(KOK / "eski.kem.in")])


def ornekler():
    r = random.Random(113)
    for _ in range(10000):
        a = r.choice([b"", b",", b"::", "ü".encode(), b"\xff", bytes([r.randrange(1, 256)])])
        s = bytes(r.randrange(256) for _ in range(r.randrange(96)))
        i = r.randrange(len(s)+1)
        yield s[:i] + a + a + s[i:], a
    for n in [0, 1, 65535, 65536, 65537]:
        yield b"x"*n, b"x"
        yield b"y"*n, b""
        yield b"\0"*n, b"z"
    yield "şğ,,İ".encode(), b","
    yield b"\xff\xc0\x80\xfe", b"\x80"
    yield bytes(range(1, 256)), b"\x7f"


def ana():
    with TemporaryDirectory(dir="build", prefix="a113-") as td:
        d = Path(td)
        x = derle(d, kaynak() + oku(KOK / "karsilastir.kem.in"))
        g, once, sonra, adlar, satir = [d / a for a in ("g", "eski", "yeni", "adlar", "satir")]
        adlar.mkdir()
        for i in range(100):
            (adlar / f"öğe-{i}").touch()
        satir.write_bytes(b"ilk\r\n\nson")
        veri = bytearray()
        for adet, (s, a) in enumerate(ornekler(), 1):
            veri += len(s).to_bytes(3, "little") + bytes([len(a)]) + s + a
        g.write_bytes(veri)
        out = kos([x, g, once, sonra, adlar, satir], program=True)
        karsilastir("adet", out.strip(), str(adet).encode())
        for p in (once, sonra):
            karsilastir(p.name, p.read_bytes(), veri)
        print(adet, "girdi,", len(veri), "bayt, dizin ve son satır OK")


if __name__ == "__main__":
    ana()
