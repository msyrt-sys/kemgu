"""Amaçlı bozmalarda yalnız yeni gövdeyi değiştir, sonucu bağımsız sına."""
import ctypes
from pathlib import Path
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "kit237"))
from sinama import Fark, P, S, bagla, bolge, derle, es, hazirla, kaynak, kirmizi, lig


def sayi(lib):
    oku = bagla(lib, "oku232", S, P, S)
    kesir = bagla(lib, "kesir232", ctypes.c_double, P, S)
    tam = bagla(lib, "tam246", S, P, ctypes.c_int64)
    kisa = bagla(lib, "kesirli64_kisa", S, P, ctypes.c_double)
    with bolge(lib) as b:
        for x in (0, -1, 2**63-1, -(2**63), 1000000000, -1000000001, 1234000056780099):
            es("dörtlü", tam(b, x), str(x).encode())
        for x in (1.5, 10.5, 100.25, 1000.125, 10000.25, 123456789.125, 12345678901234.5):
            es("basamak", kisa(b, x), str(x).encode())
        for i in range(100):
            for on in (b"1", b"-999", b"123456789", b"-123456789012"):
                s = on + f"{i:02}".encode()
                es("çift", oku(b, s), b"t"+s)
                s = on + b"." + f"{i:02}".encode()
                es("kesir", kesir(b, s).hex(), float(s).hex())
        for c in (b"/", b":", b"\xff"):
            for s in (b"1"+c+b"0", b"10"+c, b"1.0"+c, b"-0."+c):
                es("sınır", oku(b, s)[:1], b"h")
        for s in (b"-0.00", b"1.0", b"12.34", b"123.45e2", b"0.00000000000001"):
            es("kesir", kesir(b, s).hex(), float(s).hex())


GRUP = {
    "json": (sayi, "işlev tam246(x: tam64) -> metin { ver yaz(JsonDeger::Sayi(x)); }", [
        ("dörtlü", "d[i + 2] = çift[alt];", "d[i + 2] = çift[üst];"),
        ("basamak", "boy = boy + 4; }", "boy = boy + 5; }"),
        ("çift", "a * 10 + c) olarak tam64", "a * 9 + c) olarak tam64"),
        ("kesir", "m * 10 + (rakam olarak tam64)", "m * 10 + (0 olarak tam64)"),
        ("sınır", "(rakam olarak dtam32) > 9", "(rakam olarak dtam32) > 10"),
    ]),
}


def calistir():
    lig.sinirla()
    with tempfile.TemporaryDirectory(dir="build", prefix="kit246-") as td:
        d = Path(td)
        hazirla(d)
        for ad, (sina, ek, bozmalar) in GRUP.items():
            kod = kaynak(ad) + "\n" + ek
            sina(derle(d, ad, kod))
            print("EŞLİK", ad, flush=True)
            for i, (hedef, eski, yeni) in enumerate(bozmalar):
                if kod.count(eski) != 1 or eski == yeni:
                    raise ValueError((ad, hedef, eski, kod.count(eski)))
                bozuk = derle(d, f"{ad}_{i}", kod.replace(eski, yeni), True)
                kirmizi(hedef, sina, bozuk)


if __name__ == "__main__":
    calistir()
