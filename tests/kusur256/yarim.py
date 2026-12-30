"""Yirmi bozuk metinde tüm tanılar ve bitişik sağlam karşılıklar."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kapi import kabul, konum, red

# Yarım program, eksik son, beklenen ilk kod. Satır sonunu koşucu ekler.
YARIM = [
    ("işlev g(a: tam32, b: tam32) {} işlev f() { g(4,", " 2); }", "P010"),
    ("işlev f() { değişken liste = [1, 2", "]; }", "P150"),
    ("işlev f(a: tam32, b:", " tam32) {}", "P011"),
    ("işlev f() -> seçimlik<tam32", "> { ver hiç; }", "P311"),
    ("yapı İş { ad: metin;", " } işlev f() {}", "P023"),
    ("çeşit R { B(tam32),", " C } işlev f() {}", "P355"),
    ("işlev f() { değişken g = |n: tam32", "| n; }", "P140"),
    ("işlev f() { eşleş 1 { _ => {", "} } }", "P071"),
    ("işlev f() { iken doğru { ver;", " } }", "P071"),
]

# Bozuk parça, sağlam parça, kod ve hata belirtecinin başlangıcı.
BOZUK = [
    ("değişken a = 0xG;", "değişken a = 0xF;", "L013", "0x"),
    ("değişken a = 2e-;", "değişken a = 2e-1;", "L013", "2e"),
    ("değişken a = 0b2;", "değişken a = 0b1;", "L013", "0b"),
    ("değişken a = 0o9;", "değişken a = 0o7;", "L013", "0o"),
    ("değişken a = 42 + ;", "değişken a = 42 + 1;", "P010", ";"),
    ("değişken x: Dizi<tam32>= [1];", "değişken x: Dizi<tam32> = [1];", "P319", ">="),
    ("yazdir_tam(1 2);", "yazdir_tam(12);", "P122", "2"),
    ("eğer doğru {} else { yazdir_tam(1); }", "eğer doğru {} değilse { yazdir_tam(1); }",
     "P131", "(1)"),
    ("eğer doğru {} else { x = 1; iken yanlış { x = 2; } }",
     "değişken x = 0; eğer doğru {} değilse { x = 1; iken yanlış { x = 2; } }", "P131", "= 1"),
]

IKI = [
    ("işlev f() { değişken ölçü = (2 + 3;", "işlev f() { değişken ölçü = (2 + 3); }", "P110", ";"),
    ('işlev f() { değişken ç = "abc', 'işlev f() { değişken ç = "abc"; }', "L014", '"'),
]


def denetle(cg):
    if len(YARIM) + len(BOZUK) + len(IKI) != 20:
        raise ValueError("Yirmi program bekleniyor")
    for s, son, kod in YARIM:
        red(cg, s, [konum(s, kod, "")], ())
        kabul(cg, s + son)
    for parca, iyi, kod, yer in BOZUK:
        s = "işlev f() { " + parca + " }"
        red(cg, s, [konum(s, kod, yer)], ())
        kabul(cg, "işlev f() { " + iyi + " }")
    for s, iyi, kod, yer in IKI:
        red(cg, s, [konum(s, kod, yer), konum(s, "P071", "")], ())
        kabul(cg, iyi)
    print(f"Yarım ve bozuk · 20 ret, 20 onarım, {20 + len(IKI)} tanı")


if __name__ == "__main__":
    denetle(sys.argv[1])
