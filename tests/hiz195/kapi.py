"""Gerçek taban ile eşlik ve geçici LLVM kopyasında yürütülen komutlar."""
from pathlib import Path
import re
import subprocess as sp
import tempfile

from ortak import KOK, bagla, derle, kod, oku, sinirla
from kuvvet import tablo
import boy
import secmeli


TAVAN = {"json": 95000, "denetim": 90000, "kacis": 920000, "tam": 7500,
         "regex": 29000, "sinir": 22000, "say": 18000, "bayt": 18000,
         "utf8": 270000, "utf8_ic": 270000, "suz": 220000, "us": 4000}

# Her satır bağımsız bir kaynak kopyasında. Yalnız belirtilen çıktının
# değişmesi kanıt sayılır. Derleme ve süreç hataları doğrudan kapıyı düşürür.
BOZ = [
    ("denetim", "vektor_min(x) < 32 { ver yanlış; }", "yanlış { ver yanlış; }"),
    ("kacis", "dolu = dolu + adım;", "dolu = dolu + 1;"),
    ("tam", "n - ilk > 18 { sınır = ilk + 18;", "n - ilk > 17 { sınır = ilk + 17;"),
    ("regex", "vektor_alt(m) | vektor_ust(m)", "vektor_alt(m)"),
    ("sinir", "tara ve durum == 0 ve i", "tara ve i"),
    ("say", "vektor_topla(x + y) olarak tam32);\n            i", "vektor_topla(x) olarak tam32);\n            i"),
    ("utf8", "vektor_min(blok) >= 0", "doğru"),
    ("utf8_ic", "vektor_min(v) >= 0", "doğru"),
    ("suz", "(m & 4) != 0", "(m & 2) != 0"),
    ("us", "kalan = kalan % 128;", "kalan = kalan % 128 + 1;"),
]


def eski_nesne(d):
    # İki gövde tek süreçte, her birinin kendi yardımcıları ve bölgesi var.
    ll = derle(d, "eski", kod(True))
    ir = oku(ll)
    adlar = set(re.findall(r'^define .*?@([^ (]+)\(', ir, re.M))

    def ayir(m):
        ad = m[1]
        if ad not in adlar:
            return m[0]
        return '@"eski_' + ad[1:] if ad.startswith('"') else '@eski_' + ad

    ll.write_text(re.sub(r'@([\w.$]+|"[^"]+")', ayir, ir), encoding="utf-8", newline="")
    o = d / "eski.o"
    sp.run(["clang", "-O3", "-Wno-override-module", "-c", ll, "-o", o], check=True, timeout=30)
    return o


def sayac(ll):
    # Her temel bloğun sonuna, dallanmadan hemen önce tek sayaç.
    # Bu sayede phi sırası korunur. C çalışma zamanı dahil değildir.
    sonuc = []
    n = 0
    govde = False
    for satir in oku(ll).splitlines():
        s = satir.strip()
        if s.startswith("define "):
            govde = True
        elif s == "}":
            govde = False
        elif govde and satir.startswith("  ") and s and not s.startswith((";", "]", "i32 ", "i8 ")):
            n += 1
            if s.split()[0] in ("br", "ret", "switch", "unreachable"):
                sonuc.append(f"  call void @say195(i32 {n})")
                n = 0
        sonuc.append(satir)
    sonuc.append("declare void @say195(i32)")
    hedef = ll.with_suffix(".say.ll")
    hedef.write_text("\n".join(sonuc)+"\n", encoding="utf-8", newline="")
    return hedef


def prova(exe):
    cikti = sp.check_output([exe, "prova"], encoding="utf-8", timeout=10)
    return {ad: (int(fark), int(n)) for ad, fark, n in map(str.split, cikti.splitlines())}


def dene(d):
    if oku("stdlib/json.kem").count("\n".join(tablo())) != 1:
        raise ValueError("Üs tablosu farklı")
    ek = eski_nesne(d), KOK / "eslik.c"
    yeni = derle(d, "yeni", kod())
    sp.run([bagla(yeni, *ek)], check=True, timeout=30)
    sonuc = prova(bagla(sayac(yeni), *ek))
    print("LLVM", sonuc, flush=True)
    if sonuc.keys() != TAVAN.keys() or any(f or not 0 < n <= TAVAN[k] for k, (f, n) in sonuc.items()):
        raise ValueError("Komut tavanı veya eşlik")
    for ad, once, sonra in BOZ:
        metin = kod()
        if metin.count(once) != 1:
            raise ValueError((ad, once))
        ll = derle(d, "boz_" + ad, metin.replace(once, sonra))
        bozuk = prova(bagla(ll, "-O1", *ek))
        if bozuk[ad][0] != 1:
            raise ValueError("Sessiz bozma " + ad)
        print("KIRMIZI", ad, flush=True)


if __name__ == "__main__":
    sinirla()
    with tempfile.TemporaryDirectory(dir="build", prefix="hiz195-") as td:
        dene(Path(td))
        secmeli.dene(Path(td))
        boy.dene(Path(td))
    print("HIZ195 OK")
