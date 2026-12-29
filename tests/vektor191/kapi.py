"""Dalga 191. Depo kökünden, izlenen dosyalara yazmadan çalışır."""
from pathlib import Path
import subprocess as sp
import tempfile

import islemler

KOK = Path(__file__).resolve().parent
DERLEYICI = "build/kemgu"


def oku(ad):
    return (KOK / ad).read_text(encoding="utf-8")


def yaz(yol, metin):
    yol.write_text(metin, encoding="utf-8", newline="")


def derle(td, ad, kod):
    kaynak = td / (ad + ".kem")
    yaz(kaynak, kod)
    sp.run([DERLEYICI, "--check", kaynak], stdout=sp.PIPE, check=True, timeout=30)
    ir = td / (ad + ".ll")
    ir.write_bytes(sp.check_output([DERLEYICI, "--llvm", kaynak], timeout=30))
    return ir


def clang(*args):
    sp.run(["clang", "-Wno-override-module", *args], check=True, timeout=50)


def ornek(td):
    kod = islemler.temel() + oku("ornek.kem.in")
    ir = derle(td, "ornek", kod)
    for kip in ("-O0", "-O2"):
        exe = td / ("ornek" + kip + ".exe")
        clang(kip, ir, "build/kdl_runtime.o", "-o", exe)
        sp.run([exe], check=True, timeout=5)
    print("Vektör 191 örneği geçti (-O0, -O2).")


def matris_sina(td):
    import matris
    kod, tipler, deney = matris.kaynak()
    yaz(td / "tipler.inc", tipler)
    yaz(td / "deney.inc", deney)
    ir = derle(td, "matris", kod)
    kahin = td / "kahin.o"
    clang("-std=c11", "-Wall", "-Wextra", "-Wpedantic", "-Werror", "-O2",
          "-I", td, "-c", KOK / "kahin.c", "-o", kahin)
    for kip in ("-O0", "-O2"):
        exe = td / ("matris" + kip + ".exe")
        clang(kip, ir, kahin, "build/kdl_runtime.o", "-o", exe)
        print("Matris", kip, flush=True)
        sp.run([exe], check=True, timeout=40)
        clang(kip, "-target", "x86_64-linux-gnu", "-c", ir, "-o", td / ("x86" + kip + ".o"))


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(dir="build", prefix="vektor191-") as dizin:
        ornek(Path(dizin))
        matris_sina(Path(dizin))
