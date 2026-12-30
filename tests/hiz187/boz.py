"""Yalnız geçici derleme girdisini değiştir. Derleme hatası kanıt sayılmaz."""
from pathlib import Path
import tempfile

from kapi import arama, json, kesir, regex

KURALLAR = [
    (json, "uzun <= 15", "uzun < 0"),
    (json, "a.dizin[a.poz / 16] != 2", "a.dizin[a.poz / 16] != 4"),
    (json, "a.dizin[blok] == 1", "a.dizin[blok] == 5"),
    (json, "y < 1000000000.0", "y < 0.0"),
    (json, "json_ekle(d, json_kesirli(x));", "json_ekle(d, kesirli_metin(x));"),
    (regex, "eğer rx_duz(r) {", "eğer yanlış {"),
    (arama, "n >= 1024", "n < 0"),
    (arama, "kalan < m", "kalan < 0 - n"),
    (arama, "iken n - i >= 64", "iken n - i < 0"),
    (regex, "boy == n { t.sabit_boy = n;", "boy == n { t.sabit_boy = 0;"),
    (regex, "dizi_boyut(t.gecis) > 0", "dizi_boyut(t.gecis) < 0"),
    (kesir, "son > 5", "son > 6"),
    (kesir, "f == esik ve e > en_alt", "yanlış"),
    (kesir, "m % 2 != 0 ve c.son", "m % 2 == 0 ve c.son"),
    (kesir, "e < -64 veya e > 128", "yanlış"),
]

if __name__ == "__main__":
    for fn, once, sonra in KURALLAR:
        with tempfile.TemporaryDirectory(dir="build") as td:
            try:
                fn(Path(td), (once, sonra))
            except ValueError as e:
                if str(e) == once:
                    raise
                print("KIRMIZI", fn.__name__, once, str(e)[:180])
            else:
                raise SystemExit("Sessiz bozma " + once)
    print(len(KURALLAR), "bozma yakalandı")
