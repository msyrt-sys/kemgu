"""DT-SOZ-001 ile kaynak dosyasının bayt düzeyi karşılaştırması."""
from ortak import denetle


def ornekler():
    tam = "işlev f() {}".encode()
    for ad, ayir in (("cr", b"\r"), ("crlf", b"\r\n"), ("sekme", b"\t")):
        yield ad, tam.replace(b" ", ayir)
    yield "bom", b"\xef\xbb\xbf" + tam
    yield "nul", tam + b"\x00" + b" @"
    for ad, harf in (("utf8", b"\xff"), ("yarim", "ş".encode()[:1])):
        yield ad, tam + harf
    for ad, harf in (("nbsp", "\u00a0"), ("sifir", "\u200b"), ("rtl", "\u200f"),
                     ("yon", "\u202e"), ("birlesen", "\u0307"), ("kiril", "і")):
        yield ad, tam.replace(b"f", b"f" + harf.encode())
    yield "turkce", "".join(f"işlev {c}() {{}}\n" for c in "ıiİI").encode()
    yield "ayrim", "işlev ı() {} işlev f() { i(); }".encode()
    yield "buyuk", "işlev İ() {} işlev f() { I(); }".encode()


if __name__ == "__main__":
    for ad, veri in ornekler():
        print(ad, denetle(veri))
