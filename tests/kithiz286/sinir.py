"""Hızlandırılan yolları uzunluk, ilk/son konum, kaçış ve bozuk girdilerle sına."""
from pathlib import Path
import tempfile

from model import ISLER
from olc import dene, derle, hazirla


def ornekler():
    for ad in ISLER:
        yield ad, "" if ISLER.index(ad) < 12 else [], "," if ad == "bul_tum" else ""
    for n in (1, 15, 16, 17, 31, 32, 63, 64, 65, 127, 128, 129, 511, 512, 513):
        b = (" \r\n\t"*n)[:n]
        for x in (b, b+"\vş"+b, b+"! ", "a"+b, " "*n):
            yield "kirp_sol", x, ""
            yield "kirp_sag", x, ""
        for x in ("."+"a"*n, "a.b/"+"a"*n, ".gizli."+"ğ"*n, "a."+"x"*n, "a.b/"+".x"+"x"*n):
            yield "uzanti", x, ""
        for s, p in (("a"*n+"baab", "aab"), ("x"*n+"abababa", "aba"),
                     ("a"*n, "aa"), ("çş"*n, "şç"), ("x"*n, "yx"), ("x"*n, "x")):
            yield "say", s, p
        yield "json_ayristir", '"a\\t'+"x"*n+'\\nğ"', ""
        yield "yaz", "x"*n+'\n"\\\t\r', ""
        yield "sadece_harf_mi", "a"*n+"Şü", ""
    yield "kirp_sol", "\v"*128+"a", ""
    yield "kirp_sag", "a"+"\v"*128, ""
    yield "uzanti", "yol/.x", ""
    yield "say", "aaaaa", "aa"
    yield "pozisyonlar", [0, 1, 0, 1], 1
    yield "json_ayristir", r'"a\n"', ""
    yield "json_ayristir", r'"\"a"', ""
    yield "sadece_harf_mi", "Ş", ""
    for x in ("", "a", "a.", "a/b/", "a.b.c", "a/b/.a", "a/..", "a.b/x", "/a.b/.a.b"):
        yield "uzanti", x, ""
    for s, p in (("aa", ""), ("", "a"), ("ab", "abc"), ("aaaabaaaab", "aaab"),
                 ("aaaaa", "aaa"), ("ab"*3000+"c", "ab"*700+"c")):
        yield "say", s, p
    for x in (r'"\b\f\n\t\r\/\"\\"', r'"\u011f\uD83D\uDE00"', r'"a\q"', r'"x\uD800"',
              '"a\n"', '"son', '"yarım\\', r'"\u00x0"', r'"\uDC00"', r'"\u0000"', '""'):
        yield "json_ayristir", x, ""
    # Yazıcı blokta kaçıştan sonrasını yeniden koyar: her şerit, art arda kaçış, blok sonu ve kuyruk.
    for n in range(34):
        for x in ("a"*n+'"'+"b"*40, "a"*n+'\x01"\x1f'+"ğ"*12+"\\", "a"*n+"\n"*20, ('"'+"c"*n)*9):
            yield "yaz", x, ""
    for x in ("a b", "z1", "çÇğĞıİöÖşŞüÜ", "漢", "a"*128+"!", "123", "é"):
        yield "sadece_harf_mi", x, ""
        yield "sadece_rakam_mi", x, ""
    for d in ([1], [1, 1], [0]*16385, [1]*16385, [1, 2]*20000, [2, 3, 0, 1, 1, 7]):
        yield "pozisyonlar", d, 1
        yield "eslem_bul_ya_da", d, 1
        yield "sirali_dogrula", d, 1
    yield "oku_metin", "a\0b", ""


def sinir(exe):
    adet = 0
    for ad, x, p in ornekler():
        dene(exe, ad, x, p)
        adet += 1
    print("SINIR286 OK", adet)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(dir="build", prefix="sinir286-") as td:
        d = Path(td)
        hazirla(d, True)
        sinir(derle(d, "K", True)["rt"])
