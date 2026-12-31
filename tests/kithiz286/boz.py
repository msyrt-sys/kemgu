"""Bozmalar yalnız yeni modül kopyalarında. Derleme veya süreç hatası başarı sayılmaz."""
from pathlib import Path

from model import BOYLAR, ornek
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
        "json": kopya("json", ("k == 110 { dizi_ekle(sonuc, 10)", "k == 110 { dizi_ekle(sonuc, 110)")),
        "metin": kopya("metin", ("adet = adet + 1; j = 0;", "adet = adet + 1; j = önek[m - 1];"),
                        ("sekme: vektör<tam8, 16> = vektor_doldur(9)", "sekme: vektör<tam8, 16> = vektor_doldur(11)")),
        "dosya": kopya("dosya", ("son == 0 veya d[son - 1] == 47", "son == 0")),
        "dizi": kopya("dizi", ("x == hedef { dizi_ekle(sonuc, i);", "x == hedef { dizi_ekle(sonuc, i+1);")),
    }
    exe = derle(d, "H", False, bozuk)["say"]
    for ad, x, p in [
        ("json_ayristir", r'"a\nb"', ""), ("say", "aaaaa", "aa"),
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
    exe = derle(d, "Y", False, {"dizi": s})["say"]
    return dene(exe, "pozisyonlar", *ornek("pozisyonlar", BOYLAR[-1]))[0]
