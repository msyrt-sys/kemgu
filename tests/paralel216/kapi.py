"""Kurulu modülleri dışarıdan çağır, sahiplik reddini ve her öğeyi denetle."""
from pathlib import Path
import subprocess as sp
import tempfile
import os
import sys
import re

from olc import DIZIN, derle, kos, oku


def dene(td):
    for ad in ("gruplu", "paralel"):
        kod = f"kullan stdlib::{ad}::*;\n" + oku(f"../../test/stdlib/test_{ad}.kem")
        kos(derle(td, ad, kod, False))
    red = td / "red.kem"
    red.write_text(oku("red.kem.in"), encoding="utf-8", newline="")
    p = sp.run(["build/kemgu", "--check", red], capture_output=True, timeout=30)
    if p.returncode != 1 or b"[L002]" not in p.stderr + p.stdout:
        raise ValueError(("Dizi yakalayan kapanış", p))
    kod = """kullan stdlib::paralel::*;
işlev main() -> tam32 {
    değişken a: Dizi<tam32> = [];
    iken dizi_boyut(a) < 262145 {
        değişken i = dizi_boyut(a);
        dizi_ekle(a, i*1664525 + 1013904223);
    }
    a[0] = -2147483647-1;
    a[1] = 2147483647;
    a[2] = a[1];
    için x: sirala(a, metin_tam(arg_al(1)) olarak tam32) { yazdir_tam(x); }
    ver 0;
}
"""
    exe = derle(td, "sira", kod, False)
    bekle = sorted([-2**31, 2**31-1, 2**31-1] + [
        (i*1664525+1013904223+2**31) % 2**32-2**31 for i in range(3, 262145)])
    for p in (1, 2, 4, 8, 16):
        if list(map(int, kos(exe, p).stdout.split())) != bekle:
            raise ValueError(("sıralama", p))
    # Gerçek görev eşiğinde dışarı milyonlarca satır taşımadan her öğeyi sına.
    buyuk = """kullan stdlib::paralel::{ sirala };
işlev main() -> tam32 {
    değişken n = 16777216;
    değişken a: Dizi<tam32> = dizi_olustur(n);
    değişken i = 0;
    iken i < n { dizi_ekle(a, n-i); i = i+1; }
    değişken b = sirala(a, 4);
    i = 0;
    iken i < n {
        eğer b[i] != i+1 { ver 1; }
        i = i+1;
    }
    ver 0;
}
"""
    exe = derle(td, "buyuk", buyuk, False, sayac, [DIZIN / "havuz.c"])
    if kos(exe).stderr.split() != [b"1", b"1", b"0"]:
        raise ValueError("Sıralama görevi")
    print("PARALEL216 OK · gruplu, 48 dizi, L002, 6 sıralama")


def sayac(ir):
    for eski, yeni in [("gorev_basla_kapanis", "ac"), ("gorev_birlestir", "katil"),
                       ("kanal_al", "al"), ("kanal_gonder", "gonder")]:
        ad = "@kdl_" + eski + "("
        if ir.count(ad) < 2:
            raise ValueError(ad)
        ir = ir.replace(ad, "@" + yeni + "216(")
    return ir


def havuz(td):
    exe = derle(td, "havuz", oku("havuz.kem.in"), False, sayac, [DIZIN / "havuz.c"])
    for n, sinir, acilan, adet in [(8191, 3, 0, 0), (8192, 3, 3, 32), (16384, 3, 3, 32),
                                  (16384, 0, 0, 32), (16384, 1, 1, 32)]:
        p = kos(exe, n, env=dict(os.environ, RED216=str(sinir)))
        bekle = [acilan, acilan, 2*adet + (acilan+1 if adet else 0)]
        if list(map(int, p.stderr.split())) != bekle:
            raise ValueError((n, sinir, p.stderr, bekle))
    if sys.platform.startswith("linux"):
        p = kos(exe, 16384, env=dict(os.environ, UYKU216="1"))
        sure, *say = map(int, p.stderr.split())
        if not 0 <= sure < 10000000 or say != [3, 3, 68]:
            raise ValueError(p.stderr)
        print("Boş kanalda 100 ms içinde işçi CPU (ns)", sure)
    print("HAVUZ216 OK · eşik, açma, birleştirme, tam ve kısmi ret")


def matris(td):
    exe = derle(td, "matris", oku("matris.kem.in"), False, sayac, [DIZIN / "havuz.c"])
    # Satırlar 23, sütunlar 31 konumda tekrarlanır.
    tablo = [[sum(((i*259+k)%23-11)*((k*131+j)%31-15) for k in range(259))
              for j in range(31)] for i in range(23)]
    bekle = [tablo[i%23][j%31] for i in range(257) for j in range(131)]
    for acilan in (0, 1):
        p = kos(exe, env=dict(os.environ, RED216=str(acilan)))
        if (list(map(int, p.stdout.split())) != bekle
                or list(map(int, p.stderr.split())) != [acilan, acilan, 0]):
            raise ValueError(("Matris paneli veya başlatma reddi", p.stderr))
    print("MATRİS216 OK · 2 ×", len(bekle))


def satirlar(td):
    # Aynı geri çağrıları bozuk ve çalışan girdilerle, her öğeyi okuyarak dene.
    from kiyas import girdiler
    kod = girdiler(td) + oku("kiyas.kem.in").split("işlev main()", 1)[0]
    kod += """işlev main() -> tam32 {
    değişken n = metin_tam(arg_al(1)) olarak tam32;
    değişken a: Dizi<metin> = [];
    değişken satırlar = ["", "  iki söz ", "[1,2]", "[3,", "[false]", "[5,-2,7]",
        "[]", "null", metin_birlestir("a", metin_birlestir(kod_metin(9), "b"))];
    iken dizi_boyut(a) < n {
        dizi_ekle(a, metin_birlestir("", satırlar[dizi_boyut(a)%9]));
    }
    için x: satir_esle(a, kelime_say, 4) { yazdir_tam(x); }
    için x: satir_esle(a, dizi_topla, 4) { yazdir_tam(x); }
    ver 0;
}
"""
    exe = derle(td, "satir", kod, False, sayac, [DIZIN / "havuz.c"])
    for n, sinir in [(4095, 0), (4096, 2), (8193, 0), (8193, 1), (8193, 6)]:
        p = kos(exe, n, env=dict(os.environ, RED216=str(sinir)))
        acik = min(sinir, 2*max(0, min(4, n//2048)-1))
        kelime = ["", "  iki söz ", "[1,2]", "[3,", "[false]", "[5,-2,7]", "[]", "null", "a\tb"]
        bekle = [len(kelime[i%9].split()) for i in range(n)]
        bekle += [[-1, -1, sum([1, 2]), -1, -1, sum([5, -2, 7]), 0, -1, -1][i%9] for i in range(n)]
        if list(map(int, p.stderr.split())) != [acik, acik, 0] or list(map(int, p.stdout.split())) != bekle:
            raise ValueError(("Satır sırası veya katılma", n, sinir, p.stderr))
    print("SATIR226 OK · 5 koşum, sözcük ve JSON, tam ve kısmi ret")


def ornekler(td, yol, adet):
    md = oku("../../" + yol)
    bloklar = re.findall(r"```kemgu\n(.*?)```\n```cikti\n(.*?)```", md, re.S)
    if len(bloklar) != adet or md.count("```kemgu") != adet:
        raise ValueError("Örnek sayısı")
    for i, (kod, bekle) in enumerate(bloklar):
        p = kos(derle(td, f"ornek{adet}_{i}", kod, False))
        if p.stdout.decode().splitlines() != bekle.splitlines():
            raise ValueError(("Örnek çıktısı", i, p.stdout))
    print("ÖRNEK OK", yol, adet, "program")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(dir="build") as d:
        dene(Path(d))
        havuz(Path(d))
        matris(Path(d))
        satirlar(Path(d))
        ornekler(Path(d), "docs/drivers/codex216_kullanim.md", 2)
        ornekler(Path(d), "belgeler/paralel_programlama.md", 4)
