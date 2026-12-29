"""ASan'ı adayın LLVM işlevlerine ve çalışma zamanına uygular."""
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory

from dogrula130 import artimli, bellek, esle
from olcum import AILE, aile, yaz
from kapi import grafik


def dene(ir, d):
    bellek()
    s = ir.read_text(encoding="utf-8")
    # Hazır LLVM girdisine yalnız -fsanitize=address vermek gövdeleri işaretlemez.
    s, n = re.subn(r"^(define [^\n]+) \{$", r"\1 sanitize_address {", s, flags=re.M)
    if not n or n != len(re.findall("^define ", s, re.M)):
        raise ValueError(n)
    ll, nesne, x = d / "asan.ll", d / "asan.o", d / "asan"
    ll.write_text(s, encoding="utf-8", newline="")
    cc = ["clang", "-O0", "-fsanitize=address", "-fno-omit-frame-pointer"]
    subprocess.run([*cc, "-c", ll, "-o", nesne], check=True)
    simge = subprocess.check_output(["nm", "-u", nesne])
    if b"__asan_report_load" not in simge or b"__asan_report_store" not in simge:
        raise ValueError("IR yükleme veya yazma denetimi eksik")
    bellek()
    subprocess.run([*cc, nesne, "runtime/kdl_runtime.c", "-lm", "-lpthread", "-o", x], check=True)
    print("ASan işlev", n, flush=True)
    artimli(d, x)
    for ad in AILE:
        yol = yaz(d / "grafik" / ad, aile(ad, 50))
        for kip in ("--checkdump", "--llvm"):
            esle(x, kip, yol)
    print("ASan 6 grafik × 2 kip", flush=True)
    yollar = subprocess.check_output(["git", "ls-files", "-z", "test/moduller/*.kem"]).split(b"\0")[:-1]
    if not yollar:
        raise ValueError("modül yok")
    for yol in yollar:
        for kip in ("--check", "--checkdump", "--llvm"):
            esle(x, kip, yol.decode())
    print("ASan OK", len(yollar), "modül × 3 kip", flush=True)
    if len(sys.argv) > 2:
        esle(x, "--check", "--mimari", "x86_64-none", sys.argv[2])
        print("ASan kabuk OK", flush=True)
    # Normal eşik küçük grafikte bellek boşaltma yolunu sınamayabilir.
    os.environ["KEMGU_TAHLIYE_ESIK"] = "0"
    for ad in (*AILE, "çağrı", "yayım"):
        yol = yaz(d / "tahliye" / ad, grafik(ad, 30))
        esle(x, "--checkdump", yol)
    print("ASan sıfır eşik 8 grafik OK", flush=True)


if __name__ == "__main__":
    with TemporaryDirectory(dir="build/oneri", prefix="asan130-") as td:
        dene(Path(sys.argv[1]), Path(td))
