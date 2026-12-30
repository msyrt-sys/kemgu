"""Geçici kitaplıklarda bağımsız çıktı ve tek taraflı bozma denetimi."""
import ctypes as c
from pathlib import Path
import subprocess as sp
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "kit232"))
from eslik import D, I, P, S, Fark, bagla, bolge, dizi, es, hazirla, kaynak, lig, oku


def metin(lib):
    tekrar = bagla(lib, "tekrarla", S, P, S, I)
    liste = bagla(lib, "birlestir_liste", S, P, D, S)
    for kez in (-1, 0, 1, 8, 12, 15, 16, 17, 20, 32, 64, 128):
        for boy in (0, 63, 16383, 16384, 16385, 32768):
            with bolge(lib) as b:
                s = (b"abc\xff" * ((boy+3)//4))[:boy]
                es("katlama", tekrar(b, s, kez), s * kez)
    for n in (0, 1, 2, 3, 4, 5, 31, 63, 64, 65, 129):
        with bolge(lib) as b:
            l = [str(i).encode() if i % 3 else b"" for i in range(n)]
            for ay in (b"", b",", "ış".encode()):
                es("liste", liste(b, dizi(l, S), ay), ay.join(l))


GRUP = {
    "metin": (metin, [
        ("katlama", "n >= 16 ve (n & (n - 1)) == 0 {\n            ver metin_dortlu(s, n);",
         "n >= 16 ve (n & (n - 1)) == 0 {\n            ver metin_dortlu(s, n / 2);"),
        ("liste", "r = metin_birlestir(r, p);", 'r = metin_birlestir(r, "");'),
    ]),
}


def dene(d, ad, kod, sinama, boz=False):
    ll = lig.derle(d, ad, kod)
    so = ll.with_suffix(".so")
    sp.run(["clang", "-O1" if boz else "-O3", "-fPIC", "-shared",
            "-Wno-override-module", ll, d/"rt.o", "-lm", "-o", so],
           check=True, timeout=20)
    sinama(c.CDLL(str(so.resolve())))


def kirmizi(ad, islem, *args):
    try:
        islem(*args)
    except Fark as f:
        if f.args[0] != ad:
            raise
        print("KIRMIZI", ad, flush=True)
        return
    raise ValueError("Sessiz bozma " + ad)


def calistir():
    lig.sinirla()
    with tempfile.TemporaryDirectory(dir="build", prefix="kit237-") as td:
        d = Path(td)
        hazirla(d)
        for ad, (sina, bozmalar) in GRUP.items():
            kod = kaynak(ad)
            dene(d, ad, kod, sina)
            print("EŞLİK", ad, flush=True)
            for i, (hedef, eski, yeni) in enumerate(bozmalar):
                if kod.count(eski) != 1 or eski == yeni:
                    raise ValueError((ad, hedef, eski))
                kirmizi(hedef, dene, d, f"{ad}_{i}", kod.replace(eski, yeni), sina, True)


if __name__ == "__main__":
    calistir()
