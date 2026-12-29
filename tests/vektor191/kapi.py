"""Dalga 191. Depo kökünden, izlenen dosyalara yazmadan çalışır."""
import argparse
import os
import platform
from pathlib import Path
import subprocess as sp
import tempfile

import islemler
import makine
import tip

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


def mimari_ir(td, ad, hedef):
    mimari = "arm64" if hedef == "aarch64" else "x86_64"
    veri = sp.check_output([DERLEYICI, "--llvm", "--mimari", mimari, td / (ad+".kem")], timeout=30)
    if not veri.startswith(f'target triple = "{hedef}-'.encode()):
        raise ValueError(f"Beklenmeyen IR hedefi {veri[:64]}")
    ir = td / (ad + hedef + ".ll")
    ir.write_bytes(veri)
    return ir


def makine_sina(td):
    yaz(td / "temel.kem", islemler.temel())
    for hedef in ("aarch64", "x86_64"):
        ir = mimari_ir(td, "temel", hedef)
        asm = ir.with_suffix(".s")
        clang("-O2", "-target", hedef+"-linux-gnu", "-S", ir, "-o", asm)
        makine.denetle(asm.read_text(encoding="utf-8"), hedef)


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
    x86 = mimari_ir(td, "matris", "x86_64")
    kahin = td / "kahin.o"
    clang("-std=c11", "-Wall", "-Wextra", "-Wpedantic", "-Werror", "-O2",
          "-I", td, "-c", KOK / "kahin.c", "-o", kahin)
    for kip in ("-O0", "-O2"):
        exe = td / ("matris" + kip + ".exe")
        clang(kip, ir, kahin, "build/kdl_runtime.o", "-o", exe)
        print("Matris", kip, flush=True)
        sp.run([exe], check=True, timeout=40)
        clang(kip, "-target", "x86_64-linux-gnu", "-c", x86, "-o", td / ("x86" + kip + ".o"))


def panik_sina(td):
    # Sonlandırılan alt süreçlerin çekirdek dökümlerini çalışma ağacına yazma.
    if os.name == "posix":
        import resource
        resource.setrlimit(resource.RLIMIT_CORE, (0, resource.getrlimit(resource.RLIMIT_CORE)[1]))
    for ifade, ust, ileti in (("vektor_eleman(a, i)", 4, b"vektor lane indeksi"),
                              ("1 << i", 32, b"kaydirma miktari")):
        ir = derle(td, "panik", f"""
işlev dene(i: tam32) -> tam32 {{
    değişken a: vektör<tam32, 4> = vektor_doldur(0);
    ver {ifade};
}}
işlev main() -> tam32 {{
    eğer arg_sayi() > 1 {{ ver dene(-1); }}
    ver dene({ust});
}}
""")
        for kip in ("-O0", "-O2"):
            exe = td / "panik.exe"
            clang(kip, ir, "build/kdl_runtime.o", "-o", exe)
            for arg in ([], ["eksi"]):
                p = sp.run([exe, *arg], capture_output=True, timeout=8)
                if not p.returncode or b"PANIK: " + ileti + b" gecersiz" not in p.stderr:
                    raise ValueError((ifade, kip, arg, p.returncode, p.stderr))
    print("Şerit ve kaydırma sınırlarında 8 panik doğrulandı.")


def tarama(td, olc):
    kod = "".join(islemler.kaydir(i) for i in (1, 2, 4, 8))
    ir = derle(td, "hiz", kod + islemler.maske(16) + oku("tarama.kem.in"))
    simd = ["-mssse3"] if platform.machine().lower() in ("x86_64", "amd64") else []
    for kip in (("-O2",) if olc else ("-O0", "-O2")):
        exe = td / ("hiz" + kip + ".exe")
        clang(kip, *simd, "-Wall", "-Wextra", "-Wpedantic", "-Werror", ir,
              KOK / "hiz.c", "build/kdl_runtime.o", "-o", exe)
        sp.run([exe, *(["olc"] if olc else [])], check=True, timeout=20)


if __name__ == "__main__":
    secenek = argparse.ArgumentParser(description=__doc__)
    secenek.add_argument("--olc", action="store_true", help="Yalnız dört taramayı süreleriyle çalıştır")
    args = secenek.parse_args()
    with tempfile.TemporaryDirectory(dir="build", prefix="vektor191-") as dizin:
        td = Path(dizin)
        if not args.olc:
            tip.sina(td, DERLEYICI)
            panik_sina(td)
            ornek(td)
            makine_sina(td)
            matris_sina(td)
        tarama(td, args.olc)
