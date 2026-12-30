"""Aynı kuyrukta p büyük iş ve 8p küçük iş. İki durumda da toplam 2^25 adım."""
from pathlib import Path
import tempfile

from olc import derle, oku, olc

DENEY = """
işlev main() -> tam32 {
    değişken kip = metin_tam(arg_al(1)) olarak tam32;
    değişken a: Dizi<tam32> = [];
    iken dizi_boyut(a) < 65536 { dizi_ekle(a, dizi_boyut(a)); }
    bas185();
    değişken b = esle(a, |x: tam32| {
        değişken tur = 0;
        eğer kip == 0 ve x < 16384 { tur = 2048; }
        eğer kip == 1 ve x == 65535 { tur = 33554432; }
        değişken y = x;
        iken tur > 0 { y = y*y+17; tur = tur-1; }
        ver y;
    }, 4);
    bit185();
    için x: b { yazdir_tam(x); }
    ver 0;
}
"""


def denge(td):
    kaynak = oku("../../stdlib/paralel.kem")
    if kaynak.count("(8*p)") != 1:
        raise ValueError("Parça sınırı değişti")
    buyuk = derle(td, "buyuk", kaynak.replace("(8*p)", "p")+DENEY)
    kucuk = derle(td, "kucuk", kaynak+DENEY)
    for kip in (0, 1):
        a, (x,) = olc(buyuk, kip)
        b, (y,) = olc(kucuk, kip)
        if a != b or len(a.split()) != 65536:
            raise ValueError(("Dağıtım", kip))
        print(kip, x, y, round(x/y, 2), flush=True)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(dir="build") as d:
        denge(Path(d))
