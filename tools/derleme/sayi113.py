"""Öneriyi yalnız geçici kaynakta ölç. --yama ile farkı stdout'a ver."""

import difflib
import random
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from deney112 import EK, EKLER, RT, degistir, nesne, oku
from dilsinama110_ortak import SINIR, karsilastir, kos
from dilsinama110_program import KOK, c_derle


def oner(s):
    bas = "static const char *kdl_tam_metin_b("
    s = degistir(s, bas, oku(EKLER / "sayi113.inc") + "\n" + bas)
    satir = '    snprintf(buf, 24, "%lld", (long long)n);'
    s = degistir(s, satir, """    if (n >= -999999999 && n <= 999999999) {
        kdl_kisa_yaz(buf, n, n < 0);
        return buf;
    }
""" + satir)
    for imza, tam, don in [
        ("int32_t kdl_metin_tam_gecerli", True, "1"),
        ("int64_t kdl_metin_tam", True, "kisa"),
        ("int32_t kdl_metin_kesirli_gecerli", False, "1"),
        ("double kdl_metin_kesirli", False, "*s == '-' && !kisa ? -0.0 : (double)kisa"),
    ]:
        satir = imza + "(const char *s) {"
        sifirla = "        errno = 0;\n" if tam else ""
        s = degistir(s, satir, satir + f"""
    int64_t kisa;
    if (kdl_kisa_sayi(s, {int(tam)}, &kisa)) {{
{sifirla}        return {don};
    }}""")
    satir = '    char *out = (char *)kdl_bolge_ayir(kdl_b, 40);\n    if (!out) return "0";'
    # Negatif sıfır ve sıfır için %g yolu kalsın.
    return degistir(s, satir, satir + """
    if (d != 0.0 && d >= -999999999.0 && d <= 999999999.0 && (double)(int64_t)d == d) {
        kdl_kisa_yaz(out, (int64_t)d, d < 0.0);
        return out;
    }""")


def ornekler():
    yield from ["", "+", "-", "-0", "-00", "+0", " 1", "0 ", "0x10", "1.", ".5",
                "1e", "1e309", "-1e999", "1e-350", "-0.0", "NaN", "inf", "1.25",
                "1.7976931348623157e308", "4.9406564584124654e-324", "2.2250738585072014e-308"]
    for x in [0, 2**63, -(2**63), *(10**i for i in range(1, 11))]:
        for y in (x-1, x, x+1):
            yield str(y)
            yield "+" + str(y)
    r = random.Random(113)
    for i in range(10000):
        n = r.randrange(10**(1+i % 20))
        yield r.choice(["", "+", "-", "00"]) + str(n) + r.choice(["", "", "", ".1", "e-2", "x"])


def ana():
    import subprocess
    s = oku(RT)
    yeni = oner(s)
    if "--yama" in sys.argv:
        sys.stdout.writelines(difflib.unified_diff(s.splitlines(True), yeni.splitlines(True),
                                                   "a/"+str(RT), "b/"+str(RT), n=1))
        return
    with TemporaryDirectory(dir="build", prefix="sayi113-") as td:
        d = Path(td)
        sonuc = []
        ornek = list(ornekler())
        girdi = ("\n".join(ornek)+"\n").encode()
        ikili = {}
        for ad, kod in [("once", s), ("sonra", yeni)]:
            x = d / (ad + EK)
            rt = nesne(d, ad, kod)
            kos(["clang", "-O2", "-I", KOK, EKLER / "sayi113.c", rt, "-lm", "-lpthread", "-o", x])
            komut = [SINIR] if SINIR.is_file() else []
            p = subprocess.run([*komut, x, "0"], input=girdi, capture_output=True, check=True, timeout=60)
            if len(p.stdout.splitlines()) != len(ornek):
                raise ValueError(ad)
            sonuc.append(p.stdout)
            ikili[ad] = x
        karsilastir("sayı", *sonuc)
        print(len(ornek), "sayı ve yazım OK")
        if "--olc" in sys.argv:
            from olcum113 import karsilastir as olc
            c_derle(d, "sure")
            for kip in range(1, 5):
                print(kip, *olc(d, kip, {k: [x, str(kip)] for k, x in ikili.items()}))


if __name__ == "__main__":
    ana()
