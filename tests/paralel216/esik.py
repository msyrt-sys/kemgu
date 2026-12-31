"""Aynı kaynaktaki sıralı ve görevli yolların eşik taraması."""
from pathlib import Path
import tempfile

from olc import derle, olc

KOD = """kullan stdlib::paralel::*;
işlev main() -> tam32 {
    değişken n = metin_tam(arg_al(1)) olarak tam32;
    değişken p = metin_tam(arg_al(2)) olarak tam32;
    değişken tur = metin_tam(arg_al(3)) olarak tam32;
    değişken a: Dizi<tam32> = dizi_olustur(n);
    iken dizi_boyut(a) < n { dizi_ekle(a, dizi_boyut(a)%37-12); }
    bas185();
    değişken b = esle(a, |x: tam32| {
        değişken i = 0;
        değişken y = x;
        iken i < tur { y = y*y+17; i = i+1; }
        ver y;
    }, p);
    bit185();
    değişken s: tam64 = 0;
    için x: b { s = s+(x olarak tam64); }
    yazdir_tam64(s);
    ver 0;
}
"""


def esik(td):
    exe = derle(td, "esik", KOD)
    for n in (2048, 4096, 8192, 16384, 65536):
        for tur in (1, 128, 512):
            x, (a,) = olc(exe, n, 1, tur)
            y, (b,) = olc(exe, n, 4, tur)
            if x != y:
                raise ValueError((x, y))
            print(n, tur, a, b, round(a/b, 2), flush=True)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(dir="build") as d:
        esik(Path(d))
