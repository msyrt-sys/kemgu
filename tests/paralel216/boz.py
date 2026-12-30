"""Yalnız geçici derleme girdisini boz. Derleme hatası geçerli kanıt değildir."""
from pathlib import Path
import tempfile

from olc import derle, kos, oku


def boz(td, ad, once, sonra, kod):
    kaynak = oku(f"../../stdlib/{ad}.kem") + oku(f"../../test/stdlib/test_{ad}.kem")
    if kaynak.count(once) != 1:
        raise ValueError(once)
    exe = derle(td, ad, kaynak.replace(once, sonra), False)
    try:
        kos(exe)
    except RuntimeError as hata:
        if hata.args[0][1] == kod:
            print(once, "→", sonra, "kırmızı", kod, flush=True)
            return
        raise
    raise ValueError(("Sessiz bozma", once))


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(dir="build") as d:
        boz(Path(d), "gruplu", "ver -1; }\n    eğer j >= 0", "ver 0; }\n    eğer j >= 0", 2)
        boz(Path(d), "gruplu", "görüldü[x - alt] = 1;", "görüldü[x - alt] = 0;", 10)
        for eski, yeni, kod in [
            ("eğer i < 0 { i = 0;", "eğer i < 0 { i = 1;", 4),
            ("dizi_ekle(b, f(s));", "dizi_ekle(b, 0);", 11),
            ("i = n - m;\n        iken i < n { dizi_ekle(sağ, a[i]);",
             "i = n - m;\n        iken i < n { dizi_ekle(sağ, a[0]);", 11),
            ("sirala_dort(v));", "v);", 5),
            ("k < 1024", "k < 1026", 7),
            ("dizi_ekle(b, f(x));", "dizi_ekle(b, x);", 2),
            ("dizi_ekle(b, parca[i]);", "dizi_ekle(b, parca[1]);", 2),
            ("ver f(sol, son);", "ver f(son, sol);", 3),
            ("f(sol, y)", "f(y, sol)", 2),
        ]:
            boz(Path(d), "paralel", eski, yeni, kod)
