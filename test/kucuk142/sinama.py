"""G390, G154, G400, G399. Linux konak kapısı."""
import os
from pathlib import Path
import re
import resource
import subprocess
from tempfile import TemporaryDirectory
from time import monotonic

from olcum import agac, bayat, hiz, sayacli, yaz

KIM = "işlev kim<T>(x: T) -> T { ver x; }\n"
BAS = "işlev main() -> tam32 { "
ADAY = Path("build/codegen")


def denetle(x, p, tani="OK"):
    q = subprocess.run([x, "--checkdump", p], capture_output=True, timeout=15)
    if q.returncode or q.stdout != (tani + "\n").encode() or q.stderr:
        raise ValueError((p, tani, q.returncode, q.stdout[:150], q.stderr[:150]))
    if tani != "OK":
        for kip in ("--check", "--llvm"):
            q = subprocess.run([x, kip, p], capture_output=True, timeout=15)
            if q.returncode != 1 or tani.split()[0].encode() not in q.stderr or (kip == "--llvm" and q.stdout):
                raise ValueError((p, kip, tani, q.returncode, q.stderr[:150]))


def asan(d, ir, ad, *, yigin=False):
    # -fsanitize=address tek başına hazır IR'ın bellek erişimlerini denetlemez.
    s, n = re.subn(rb"^(define [^\n]+) \{$", rb"\1 sanitize_address {", ir, flags=re.M)
    if not n or n != len(re.findall(b"^define ", ir, re.M)):
        raise ValueError(("ASan işlev sayısı", n))
    o, x = d / (ad + ".o"), d / ad
    cc = ["clang", "-O0", "-fsanitize=address", "-fno-omit-frame-pointer"]
    # Küçük kapanışlarda yalnız aynı yığın yuvasına yazıp okuma var.
    ek = []
    if yigin:
        ek = ["-mllvm", "-asan-skip-promotable-allocas=false", "-mllvm", "-asan-opt-stack=false",
              "-mllvm", "-asan-opt-same-temp=false", "-mllvm", "-asan-use-stack-safety=false"]
    q = subprocess.run([*cc, *ek, "-c", "-x", "ir", "-", "-o", o], input=s, capture_output=True)
    if q.returncode:
        raise ValueError(("IR", q.stderr.decode()[:300]))
    simge = subprocess.check_output(["nm", "-u", o])
    if b"__asan_report_load" not in simge or b"__asan_report_store" not in simge:
        raise ValueError(("ASan bellek erişimleri eksik", ad))
    rt = d / "rt.o"
    if not rt.exists():
        subprocess.run([*cc, "-c", "runtime/kdl_runtime.c", "-o", rt], check=True)
    subprocess.run([*cc, o, rt, "-lm", "-lpthread", "-o", x], check=True)
    return x


def deger(d, x, s, sonuc):
    p = yaz(d / "deger.kem", s)
    denetle(x, p)
    q = subprocess.run([x, "--llvm", p], capture_output=True, timeout=15)
    if q.returncode or q.stderr or not q.stdout:
        raise ValueError(("üretici", q.returncode, q.stderr[:150]))
    y = asan(d, q.stdout, "deger", yigin=True)
    q = subprocess.run([y], capture_output=True, timeout=10)
    if q.returncode != sonuc or q.stderr or q.stdout:
        raise ValueError(("değer", sonuc, q.returncode, q.stderr[:150]))


def kat(n, x):
    return "(|| { ver kim(" * n + x + "); })()" * n


def kapanis(d, x):
    for n in (2, 3, 5):
        s = KIM + BAS
        for i, (tip, v, bek) in enumerate((
                ("tam32", "bir()", "1"), ("tam64", "8589934599", "8589934599"),
                ("metin", '"İz"', '"İz"'), ("kesirli64", "42.75", "42.75"),
                ("tam64", "bir()", "1"), ("kesirli64", "bir()", "1.0"),
                ("", "bir()", "1"))):
            t = ": " + tip if tip else ""
            s += f"değişken a{i}{t} = {kat(n, v)};\n"
            kosul = f"metin_esit(a{i}, {bek})" if tip == "metin" else f"a{i} == {bek}"
            s += f"eğer ({kosul}) == yanlış {{ ver {i+1}; }}\n"
        deger(d, x, s + "ver 42; }\n", 42)
    deger(d, x, KIM + BAS + "ver " + kat(1, "bir()") + "; }\n", 1)
    print("G400 ASan 3 × 7 değer ve tek kat OK", flush=True)


def literal(d, x):
    def yol(t, n):
        tur = ": " + t if t else ""
        return yaz(d / "sinir.kem", BAS + f"değişken a{tur} = {n}; ver 0; }}\n")

    for t, sut in (("", 42), ("tam64", 49), ("tam32", 49), ("dtam64", 50), ("kesirli64", 53)):
        for n in (-2**63-1, -2**64+1, -2**64, -10**29):
            ek = "\nT001\t1\t26" if t == "kesirli64" else ""
            denetle(x, yol(t, n), f"T043\t1\t{sut}" + ek)
    for t, n in (("", -2**63), ("tam64", -2**63), ("dtam64", 2**64-1)):
        p = yol(t, n)
        denetle(x, p)
        for kip in ("--check", "--llvm"):
            q = subprocess.run([x, kip, p], check=True, capture_output=True)
            if q.stderr or not q.stdout:
                raise ValueError((kip, t, n))
    print("G399 20 red ve 3 kabul OK", flush=True)


def dogruluk(d, x):
    for s, yer in ((agac("ca", 3, '"a"'), "4\t125"),
                   (agac("krg", 3).replace("b: 1", 'b: "a"', 1), "3\t83"),
                   (agac("generic", 3).replace("f::<A0>(A0", "f::<A0>(A1"), "6\t9"),
                   (KIM + BAS + "değişken a: tam32 = " + kat(2, '"a"') + "; ver a; }\n", "2\t26")):
        denetle(x, yaz(d / "red.kem", s), "T001\t" + yer)
    golge = agac("ca", 3).replace("değişken s =", 'değişken x: metin = "dış"; değişken s: tam32 =')
    deger(d, x, golge.replace("ver 0;", "ver s;"), 1)
    kapanis(d, x)
    literal(d, x)


if __name__ == "__main__":
    bas = monotonic()
    resource.setrlimit(resource.RLIMIT_STACK, (8 * 1024**2, resource.getrlimit(resource.RLIMIT_STACK)[1]))
    os.environ["ASAN_OPTIONS"] = "detect_leaks=1:halt_on_error=1"
    with TemporaryDirectory(dir="build", prefix="kucuk142-") as td:
        d = Path(td)
        dogruluk(d, ADAY)
        x = sayacli(d, Path("selfhost/codegen.kem").read_text(encoding="utf-8"))
        bayat(d, x)
        for ad in ("ca", "krg", "generic"):
            hiz(d, x, ad, ADAY)
    print("küçük142 OK", round(monotonic()-bas, 2), "s")
