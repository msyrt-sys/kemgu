"""Yamaları yalnızca build altındaki taze bir kopyada derle."""
from pathlib import Path
import subprocess

KAYNAK = Path("selfhost/codegen.kem")
YAMALAR = Path("docs/drivers/codex250_yamalar")
TOHUM = Path("build/kurucu")


def kopyala(d):
    if d.resolve().parent != Path("build").resolve():
        raise ValueError(d)
    p = d / KAYNAK.name
    with p.open("xb") as f:
        f.write(KAYNAK.read_bytes())
    for yama in sorted(YAMALAR.glob("*.patch")):
        subprocess.run(["git", "apply", "-p2", f"--directory={d}", yama], check=True)
    return p


def derle(p, derleyici=TOHUM):
    r = subprocess.run([derleyici, "--llvm", "--tahliye", p], check=True, capture_output=True)
    if r.stderr or r.stdout.count(b"\ndefine ") < 500:
        raise ValueError((p, r.stderr))
    return r.stdout


def bagla(d, ad, ir, hizli=False):
    ll = d / (ad + ".ll")
    ll.write_bytes(ir)
    ikili = d / ad
    ek = ["-O2", "-flto", ll, "build/kdl_runtime_lto.o"] if hizli else [
        "-O0", ll, "build/kdl_runtime_lto.ll"]
    subprocess.run(["clang", *ek, "-o", ikili], check=True)
    return ikili
