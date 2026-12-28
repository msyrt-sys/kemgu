"""Önerileri ayrı kopyada sırayla kur. Yalnız depo kökünde, 2 GiB kapsam içinde çağır."""
from argparse import ArgumentParser
from collections import Counter
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, "test/buyume124")
from aile import kaynak, yaz
from modul126 import ornekler

KAYNAK = Path("selfhost/codegen.kem")
YAMA = Path("docs/drivers/codex126")


def kopyala(d, gruplar):
    (d / "selfhost").mkdir()
    for f in (KAYNAK, Path("selfhost/konak.kem")):
        shutil.copyfile(f, d / f)
    for grup in gruplar:
        for i in range(1, {"N": 14, "B": 2, "C": 1}[grup] + 1):
            yama = YAMA / f"{grup}126_{i:02}.patch"
            for sec in (["--check"], []):
                subprocess.run(["git", "apply", *sec, "--directory=" + str(d), yama], check=True)


def kur(d, lto=False):
    x = d / "x"
    x.unlink(missing_ok=True)
    for ad, derleyici in (("ilk", "build/codegen"), ("iki", x)):
        ir = d / (ad + ".ll")
        with ir.open("wb") as f:
            subprocess.run([derleyici, "--llvm", "--tahliye", d / KAYNAK], stdout=f, check=True)
        if ad == "ilk":
            bayrak = (["-O2", "-flto", "-x", "ir", ir, "-x", "none", "build/kdl_runtime_lto.o"]
                      if lto else ["-O0", ir, "build/kdl_runtime.o", "-lm", "-lpthread"])
            subprocess.run(["clang", *bayrak, "-o", x], check=True)
    if not ir.stat().st_size or ir.read_bytes() != (d / "ilk.ll").read_bytes():
        raise ValueError("iki kuşak eşit değil")
    return x


def esle(x):
    yollar = subprocess.check_output(["git", "ls-files", "-z", "*.kem"]).split(b"\0")[:-1]
    if not yollar:
        raise ValueError("boş korpus")
    for kip in ("--checkdump", "--llvm"):
        say = Counter()
        for yol in yollar:
            a, b = [subprocess.run([ikili, kip, os.fsdecode(yol)], capture_output=True, timeout=45)
                    for ikili in ("build/codegen", x)]
            if (a.returncode not in (0, 1) or (kip == "--checkdump" and (a.returncode or not a.stdout))
                    or (a.returncode, a.stdout, a.stderr) != (b.returncode, b.stdout, b.stderr)):
                raise ValueError((kip, yol, a.returncode, b.returncode))
            say[a.returncode] += 1
        print(kip, len(yollar), dict(say), flush=True)


def sayac(d):
    s = (d / KAYNAK).read_text(encoding="utf-8")
    for ad in ("parse_program", "modul_yukle", "ag_ac"):
        i = s.index("{", s.index("işlev " + ad + "(")) + 1
        s = s[:i] + f'\n    yazdir_hata("{ad}");' + s[i:]
    (d / KAYNAK).write_text(s, encoding="utf-8", newline="")
    x = kur(d)
    for ad, program in [*ornekler(), *((str(n), kaynak("kullan", n, True)) for n in (70, 140, 400))]:
        with TemporaryDirectory(dir=d) as td:
            dosyalar = {k if k.endswith(".kem") else k + ".kem": v for k, v in program.items()}
            for f in dosyalar:
                Path(td, f).parent.mkdir(exist_ok=True)
            yol = yaz(td, dosyalar)
            r = subprocess.run([x, "--checkdump", yol], capture_output=True, check=True, timeout=45)
            say = Counter(r.stderr.decode().splitlines())
            if say["parse_program"] != len(dosyalar) or not r.stdout:
                raise ValueError((ad, len(dosyalar), say))
            print(ad, dict(say), flush=True)


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("grup", choices=["N", "NB", "NC", "NBC"])
    p.add_argument("--esle", action="store_true")
    p.add_argument("--say", action="store_true")
    p.add_argument("--lto", action="store_true")
    a = p.parse_args()
    Path("build/oneri").mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir="build/oneri") as td:
        d = Path(os.path.relpath(td))
        kopyala(d, a.grup)
        if a.say:
            if "B" not in a.grup or a.esle or a.lto:
                p.error("--say yalnız NB veya NBC ile ayrı koşulur")
            sayac(d)
        else:
            x = kur(d, a.lto)
            if a.esle:
                esle(x)
            if a.grup == "N":
                subprocess.run([sys.executable, "-B", "tools/derleme/dizin126.py", d], check=True)
            for grup, ad in (("B", "modul"), ("C", "cesit")):
                if grup in a.grup:
                    subprocess.run([sys.executable, "-B", f"tools/derleme/{ad}126.py", x], check=True)
