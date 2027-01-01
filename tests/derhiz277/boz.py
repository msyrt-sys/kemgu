"""Aynı çıktıyı üreten daha pahalı yolları tek tek eski tohumla kur."""
from pathlib import Path
import subprocess as sp
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kapi import TAVAN, denetle, kapi, metin, yaz


def bozmalar():
    yield "kb", "kb", "ver (dizi_al(kp, i) olarak tam32) & 255;", """değişken b: tam32 = dizi_al(kp, i) olarak tam32;
    eğer b < 0 { ver b + 256; }
    ver b;"""
    yield "lex", "lex_et", "eğer bosluk_mu(tb)", "eğer bosluk_mu(kb(kaynak, pos))"
    yield "harf", "harf_mi", "(((b | 32) - 97) olarak dtam32) < 26", "(b >= 97 ve b <= 122) veya (b >= 65 ve b <= 90)"
    for ad, fn in (("özet", "fh_ozet"), ("yazım", "yaz_str")):
        yield ad, fn, "iken i <= n - 4", "iken yanlış ve (i <= n - 4)"


def boz():
    s = metin(Path("selfhost/codegen.kem"))
    for ad, fn, eski, yeni in bozmalar():
        i = s.index("işlev " + fn + "(")
        j = s.index("\n}", i)
        if s[i:j].count(eski) != 1 or eski == yeni:
            raise ValueError(fn)
        with TemporaryDirectory(dir="build", prefix="boz277-") as td:
            d = Path(td)
            yaz(d/"boz.kem", s[:i] + s[i:j].replace(eski, yeni) + s[j:])
            with (d/"boz.ll").open("wb") as cikti:
                sp.run(["build/kurucu", "--llvm", "--tahliye", d/"boz.kem"], stdout=cikti, check=True)
            try:
                kapi(d, d/"boz.ll")
            except ValueError as hata:
                if hata.args[0] != "Tavan" or ad not in hata.args[1]:
                    raise
                print("KIRMIZI", fn, hata, flush=True)
            else:
                raise ValueError(("Bozma kaçtı", fn))
    denetle(TAVAN)
    for ad, n in TAVAN.items():
        try:
            denetle({**TAVAN, ad: n + 1})
        except ValueError as hata:
            if hata.args != ("Tavan", [ad]):
                raise
        else:
            raise ValueError(ad)
    print("KIRMIZI 6 tek komut aşımı")


if __name__ == "__main__":
    boz()
