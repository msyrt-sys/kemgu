"""Modül grafikleri ve yalnız geçici LLVM kopyasına eklenen sayaçlar."""
import re
import subprocess
from pathlib import Path

AILE = ("zincir", "yelpaze", "elmas", "yıldız", "ortak", "büyük")
SAYAC = ("kaynak_oku", "lex_et", "parse_program", "capraz_imza_tasi", "modul_yukle")
HAZIRLIK = "imza_hazırlığı"
YUKLE = "kullan_yukle_hepsi"


def aile(ad, n):
    def islev(i):
        return f"genel işlev f{i}() -> tam32 {{ ver {i}; }}\n"

    def al(i):
        return f"kullan m{i};\n"

    ortak = ad in ("yıldız", "ortak", "büyük")
    if ad not in AILE or n < 1:
        raise ValueError((ad, n))
    dosya = {}
    if ortak:
        dosya["pay"] = "".join(islev(n + i) for i in range(64 if ad == "büyük" else 1))
    for i in range(n):
        on = ""
        if ad == "zincir" and i:
            on = al(i - 1)
        if ad == "elmas" and i >= 2:
            k = (i // 2 - 1) * 2
            on = al(k) + al(k + 1)
        if ortak:
            on = "genel kullan pay::*;\n" if ad == "yıldız" else "kullan pay;\n"
        dosya[f"m{i}"] = on + islev(i)
    ilk = {"elmas": max(0, n - (n % 2 or 2)), "zincir": n - 1}.get(ad, 0)
    dosya["ana"] = "".join(al(i) for i in range(ilk, n)) + (
        f"işlev main() -> tam32 {{ ver m{n-1}::f{n-1}(); }}\n")
    return dosya


def yaz(d, dosyalar):
    for ad, metin in dosyalar.items():
        yol = d / (ad + ".kem")
        yol.parent.mkdir(parents=True, exist_ok=True)
        yol.write_text(metin, encoding="utf-8", newline="")
    return d / "ana.kem"


def kur(d, ir, hizli=False):
    s = ir.read_text(encoding="utf-8")
    for i, isim in enumerate((*SAYAC, YUKLE)):
        def ekle(m):
            govde = m[0]
            if isim == "capraz_imza_tasi":
                # İki gezinti art arda yapılır. İlkini bir hazırlık say.
                desen = r"^  %\d+ = call i32 @itd_gez\("
                if len(re.findall(desen, govde, re.M)) != 2:
                    raise ValueError("yalın ve nitelikli imza geçişi bulunamadı")
                govde = re.sub(desen, r"  call void @say130(i32 6)\n\g<0>", govde, count=1, flags=re.M)
            if isim == YUKLE:
                govde, adet = re.subn(r"^  ret ", "  call void @say130(i32 -1)\n  ret ", govde, flags=re.M)
                if not adet:
                    raise ValueError("yükleyici dönüşü yok")
            return govde.replace("entry:\n", f"entry:\n  call void @say130(i32 {i})\n", 1)
        s, adet = re.subn(r"^define [^\n]+@" + isim + r"\([^\n]*\) \{\nentry:\n.*?^}", ekle, s,
                          flags=re.M | re.S)
        if adet != 1:
            raise ValueError((isim, adet))
    ll = d / "say.ll"
    ll.write_text(s + "\ndeclare void @say130(i32)\n", encoding="utf-8", newline="")
    x = d / "say"
    bayrak = ["-O2", "-flto"] if hizli else ["-O0"]
    subprocess.run(["clang", *bayrak, ll, Path(__file__).with_name("say.c"),
                    "build/kdl_runtime_lto.o" if hizli else "build/kdl_runtime.o",
                    "-lm", "-lpthread", "-o", x], check=True)
    return x


def say(sonuc):
    m = re.fullmatch(rb"M130((?: \d+){8})\n", sonuc)
    if not m:
        raise ValueError(sonuc[:250])
    deger = list(map(int, m[1].split()))
    if min(deger[:3]) < 1 or deger[5] > deger[3] or not 0 <= deger[-2] <= deger[-1]:
        raise ValueError(deger)
    return deger
