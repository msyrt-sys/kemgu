"""Bozmalar yalnız yeni modül kopyalarında. Derleme veya süreç hatası başarı sayılmaz."""
from pathlib import Path

from olc import Fark, dene, derle, oku


def kopya(modul, *degisim):
    s = oku(Path("stdlib")/(modul+".kem"))
    for eski, yeni in degisim:
        if s.count(eski) != 1:
            raise ValueError((modul, eski, s.count(eski)))
        s = s.replace(eski, yeni)
    return s


def eslik(d):
    # Ayrı girişlerden ulaşılır. Kırpma yardımcısını iki yönde de sına.
    bozuk = {
        "json": kopya("json", ("k == 34 { ver 34; }", "k == 34 { ver 33; }"),
                       ("k == 110 { ver 10; }", "k == 110 { ver 110; }"),
                       ("m = m >> (adım + 1);", "m = 0;")),
        "metin": kopya("metin", ("u < 195 veya u > 197", "u < 195 veya u > 196"),
                        ("adet = adet + 1; j = 0;", "adet = adet + 1; j = önek[m - 1];"),
                        ("sekme: vektör<tam8, 16> = vektor_doldur(9)", "sekme: vektör<tam8, 16> = vektor_doldur(11)")),
        "dosya": kopya("dosya", ("son == 0 veya metin_bayt(yol, son - 1) == 47", "son == 0")),
        "dizi": kopya("dizi", ("x == hedef { dizi_ekle(sonuc, i);", "x == hedef { dizi_ekle(sonuc, i+1);")),
    }
    exe = derle(d, "H", False, bozuk)["say"]
    for ad, x, p in [
        ("json_ayristir", r'"a\n"', ""), ("json_ayristir", r'"\"a"', ""), ("yaz", 'abcdef"'*8, ""),
        ("sadece_harf_mi", "Ş", ""), ("say", "aaaaa", "aa"),
        ("kirp_sol", "\v"*128+"a", ""), ("kirp_sag", "a"+"\v"*128, ""),
        ("uzanti", "yol/.x", ""), ("pozisyonlar", [0, 1, 0, 1], 1),
    ]:
        try:
            dene(exe, ad, x, p)
        except Fark:
            print("KIRMIZI eşlik", ad)
        else:
            raise ValueError(("Bozma kaçtı", ad))


def agir(d):
    # Doğru çıktı korunur, yeterli ilk kapasite kaldırılınca yavaş kola düşer.
    s = kopya("dizi", ("Dizi<tam32> = dizi_olustur(yer);", "Dizi<tam32> = dizi_olustur(0);"))
    metin = kopya("metin", ("vektor_esit(v, bos)) { i = i + 16;", "vektor_esit(v, bos)) { i = i + 1;"),
                  ("vektor_esit(v, bos)) { son = son - 16;", "vektor_esit(v, bos)) { son = son - 1;"))
    return derle(d, "Y", False, {"dizi": s, "metin": metin})["say"]


def json_boy(d):
    # Fazla/eksik ilk kapasite çıktıdan görülmez. Her ASCII baytını
    # hem tam blokta hem kuyrukta 19 kere yazarak iç hesabı ayrıca ölç.
    from olc import CC, kos, yaz
    program = """
işlev main() -> tam32 {
    değişken i = 1;
    iken i < 128 {
        değişken s = "";
        değişken j = 0;
        iken j < 19 {
            s = metin_birlestir(s, kod_metin(i));
            j = j + 1;
        }
        yazdir_tam(json_metin_boy(s) olarak tam32);
        i = i + 1;
    }
    ver 0;
}
"""
    def olc(kod):
        f = d/"boy.kem"
        yaz(f, kod+program)
        kos("build/kemgu", "--check", f)
        ll = d/"boy.ll"
        yaz(ll, kos("build/kemgu", "--llvm", f))
        exe = d/"boy"
        kos(*CC, "-O2", ll, "build/kdl_runtime.o", "-lm", "-o", exe)
        return list(map(int, kos(exe).split()))

    def en(i):
        if i in (9, 10, 13, 34, 92):
            return 2
        return 6 if i < 32 else 1

    hedef = [2 + 19*en(i) for i in range(1, 128)]
    if olc(kopya("json")) != hedef:
        raise ValueError("JSON boyu")
    s = kopya("json", ("vektor_sec(kısa, bir, beş)", "vektor_sec(kısa, bir, bir)"))
    fark = [i for i, (x, y) in enumerate(zip(hedef, olc(s), strict=True), 1) if x != y]
    if fark != [i for i in range(1, 128) if en(i) == 6]:
        raise ValueError(("JSON uzun kaçış bozması", fark))
    print("KIRMIZI JSON boyu", len(fark), "/", len(hedef))


def uzayan(d):
    # Boy sorulduktan sonra uzayan büyük dosya: eklenen NUL satırları sessizce kesmemeli.
    from olc import CC, kos, yaz
    kosucu = d/"uzayan.c"
    yaz(kosucu, r'''#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
int64_t kdl_dosya_boyut(const char *);
int64_t boy286(const char *yol) {
    static int kez;
    int64_t n = kdl_dosya_boyut(yol);
    FILE *f = fopen(yol, "ab");
    if (!f || (!kez++ && fwrite("x\0gizli\n", 1, 8, f) != 8) || fclose(f)) abort();
    return n;
}
''')
    program = """
işlev main() -> tam32 {
    eşleş oku_satirlar("YOL") {
        tamam(d) => { yazdir_tam(dizi_boyut(d)); }
        hata(h) => { yazdir_metin(h); }
    }
    ver 0;
}
"""
    def olc(kod):
        f = d/"uzayan.kem"
        veri = d/"uzayan.txt"
        veri.write_bytes(b"satir 0123\n"*30000)
        yaz(f, kod+program.replace("YOL", veri.as_posix()))
        kos("build/kemgu", "--check", f)
        ir = kos("build/kemgu", "--llvm", f).replace("@kdl_dosya_boyut(", "@boy286(")
        ll = d/"uzayan.ll"
        yaz(ll, ir)
        exe = d/"uzayan"
        kos(*CC, "-O2", ll, kosucu, "build/kdl_runtime.o", "-lm", "-o", exe)
        return kos(exe).strip()

    if (r := olc(kopya("dosya"))) != "dosyada NUL bayti var":
        raise ValueError(("Uzayan dosya", r))
    r = olc(kopya("dosya", ("olarak tam64) == bilinen {", "olarak tam64) >= bilinen {")))
    if r != "30001":
        raise ValueError(("Uzayan dosya bozması", r))
    print("KIRMIZI uzayan dosya", r)
