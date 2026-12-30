"""Bağımsız kâhin: python3 -B tests/tutar266/aritmetik.py"""
import math
from pathlib import Path
import sys
import tempfile

# Başvuru260 ve bu kapının ayrı boz.py dosyaları var.
onceki = sys.path.copy()
try:
    sys.path.insert(0, "tests/basvuru260")
    import kosum
finally:
    sys.path[:] = onceki

SAY = "temel::sayisal"
MAT = "temel::matematik"
ALT = -(2**31)


def dene(ad, kod, satirlar, panik=False, bozma=None, neden=None):
    with tempfile.TemporaryDirectory(dir="build", prefix="tutar266-") as td:
        yer = Path(td)
        if bozma:
            modul, eski, yeni = bozma
            yol = Path("stdlib", *modul.split("::")).with_suffix(".kem")
            metin = yol.read_text(encoding="utf-8")
            if metin.count(eski) != 1 or kod.count("stdlib::" + modul + "::") != 1:
                raise ValueError(f"{ad} bozma yeri tek olmalı")
            (yer / "denek.kem").write_text(metin.replace(eski, yeni), encoding="utf-8", newline="")
            kod = kod.replace("stdlib::" + modul + "::", "denek::")
        ikili = kosum.derle(yer, kod)
        r = kosum.calistir(ikili, False, panik or bool(bozma))
        beklenen = kosum.belge.Ornek(ad, kod, "".join(f"{x}\n" for x in satirlar), panik)
        try:
            kosum.dogrula(beklenen, r)
        except ValueError:
            if not bozma:
                raise
            if isinstance(neden, int):
                ayirt = r.returncode == neden
            elif isinstance(neden, bytes):
                ayirt = r.returncode == 0 and r.stdout.replace(b"\r\n", b"\n") == neden
            else:
                ayirt = r.returncode != 0 and neden.encode() in r.stderr
            if not ayirt:
                raise
            print("KIRMIZI", ad, r.returncode, r.stderr.decode().strip() or r.stdout[:64])
            return
        if bozma:
            raise AssertionError(f"Sessiz bozma {ad}")
        print(ad, len(satirlar), "satır")


def program(modul, satirlar):
    return f"kullan stdlib::{modul}::*;\nişlev main() -> tam32 {{\n" + "".join(
        f"yazdir_tam({x});\n" for x in satirlar) + "ver 0;\n}\n"


def denetle():
    ciftler = [(x, y) for x in (0, 1, 7, 12, 100000) for y in (0, 1, 7, 18, 100000)]
    for modul, kat, bolen in [(SAY, "ekok", "obe"), (MAT, "ikili_ekok", "ikili_obeb")]:
        kod = program(modul, [f"{f}({x}, {y})" for x, y in ciftler for f in (kat, bolen)])
        dene(kat, kod, [f(x, y) for x, y in ciftler for f in (math.lcm, math.gcd)])
    dene("boş ve geniş", """kullan stdlib::temel::matematik::*;
kullan stdlib::temel::sayisal::{ekok};
işlev main() -> tam32 {
    değişken bos: Dizi<tam32> = dizi_olustur(0);
    yazdir_tam(ekok_dizi(bos));
    yazdir_tam(obeb_dizi(bos));
    değişken a: tam64 = 0;
    değişken b: tam64 = 8589934592;
    yazdir_tam64(ekok(a, a));
    yazdir_tam64(ekok(b, b));
    ver 0;
}
""", [math.lcm(), math.gcd(), math.lcm(0, 0), math.lcm(2**33, 2**33)])
    for ad, f, diziler in [
        ("ekok_dizi", math.lcm, [[50000, 50001, 0], [0, ALT], [ALT, 0], [-3, 4], [7], [0]]),
        ("obeb_dizi", math.gcd, [[ALT, 2], [-6, ALT], [ALT, -1], [-7, -21], [-7], [0]])]:
        kod = program(MAT, [f"{ad}({d})" for d in diziler])
        dene(ad, kod, [f(*d) for d in diziler])
    for modul, islem, neden in [
        (SAY, "ekok(50000, 50001)", "ekok"),
        (MAT, "ekok_dizi([50000, 50001])", "ikili_ekok"),
        (MAT, f"obeb_dizi([{ALT}])", "mutlak")]:
        dene(islem, program(modul, [islem]),
             [f"PANIK: sonuc donus tipine sigmiyor ({neden})", "PANIK: sifira bolme"], True)
    for modul, islem, sonuc, eski, yeni, neden in [
        (SAY, "ekok(0, 0)", 0, "eğer a == sifir_t veya b == sifir_t { ver sifir_t; }",
         "", "sifira bolme"),
        (MAT, "ekok_dizi([50000,50001,0])", 0, "için x: xs { eğer x == 0 { ver 0; } }",
         "", "sigmiyor (ikili_ekok)"),
        (MAT, f"obeb_dizi([{ALT},2])", 2, "g = ikili_obeb(g, x);",
         "g = ikili_obeb(g, mutlak(x));", "sigmiyor (mutlak)")]:
        dene(islem, program(modul, [islem]), [sonuc],
             bozma=(modul, eski, yeni), neden=neden)

    kod = Path("tests/tutar266/sozlesme.kem").read_text(encoding="utf-8")
    cevap = ["eksik", 41, 41 + 1, 41, "temsil edilemeyen kod noktasi"]
    dene("sözleşme", kod, cevap)
    for modul, eski, yeni, neden in [
        ("sonuc", "ver k_bagla_tam(r, devam);", "ver devam(41);", "41\nolmamalı\n41\n42\n41\ntemsil edilemeyen kod noktasi\n".encode()),
        ("kesir", "ver a[0] == b[0] ve a[1] == b[1];",
         "ver kesir_carpim(a[0], b[1]) == kesir_carpim(b[0], a[1]);", 2),
        ("json", "temsil edilemeyen kod noktasi", "gecersiz", b"eksik\n41\n42\n41\ngecersiz\n")]:
        dene(modul, kod, cevap, bozma=(modul, eski, yeni), neden=neden)


if __name__ == "__main__":
    denetle()
