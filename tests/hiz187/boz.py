"""Yalnız geçici derleme girdisini değiştir. Derleme hatası kanıt sayılmaz."""
from pathlib import Path
import tempfile

from kapi import arama, json, kesir, regex

KURALLAR = [
    (json, "uzun <= 15", "uzun < 0"),
    # [D-1775] Girdiye yazan tek deyim görünümü bozar; `iken doğru` her kapta bölge açar. İkisinde de çıktı aynı kalır.
    (json, "    değişken a: JsonAyristirici = JsonAyristirici {", "    b[0] = b[0];\n    değişken a: JsonAyristirici = JsonAyristirici {"),
    (json, "ja_it(a, JsonDeger::Dizi(ogeler));\n        ver i + 1;\n    }\n    iken i >= 0 {", "ja_it(a, JsonDeger::Dizi(ogeler));\n        ver i + 1;\n    }\n    iken doğru {"),
    # [D-1779] Kök yığını: ortaklık bırakılırsa bellek, artık gözden kaçarsa çıktı, iç kaptan önce ayrılmazsa bellek bozulur.
    (json, "eğer dizi_boyut(d) == a.tepe { ver d; }", "eğer yanlış { ver d; }"),
    (json, "eğer dizi_boyut(d) == a.tepe { ver d; }", "eğer doğru { ver d; }"),
    (json, "eğer dizi_boyut(d) == a.ad_tepe { ver d; }", "eğer doğru { ver d; }"),
    (json, "ver c == 91 veya c == 123;", "ver c == 0;"),
    (json, "sabit JA_YIGIN: tam32 = 64;", "sabit JA_YIGIN: tam32 = 32;"),
    (json, "değişken dar = bas + 8;", "değişken dar = n;"),
    (json, "json_dort(t, ilk + 1, 97, 108, 115, 101)", "json_dort(t, ilk + 1, 97, 108, 115, 115)"),
    (json, "a.tampon = metin_baytlari(a.kaynak);", "a.tampon = metin_baytlari(a.dizgi);"),
    (json, "y < 1000000000.0", "y < 0.0"),
    (json, "json_ekle(t, k, json_kesirli(x));", "json_ekle(t, k, kesirli_metin(x));"),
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
