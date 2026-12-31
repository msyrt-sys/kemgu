"""Yamaları yalnızca build altındaki taze bir kopyada derle."""
from pathlib import Path
import subprocess

KAYNAK = Path("selfhost/codegen.kem")
YAMALAR = Path("docs/drivers/codex250_yamalar")
TOHUM = Path("build/kurucu")


def kopyala(d):
    if d.resolve().parent != Path("build").resolve():
        raise ValueError(d)
    d = d.resolve().relative_to(Path.cwd())
    p = d / KAYNAK.name
    with p.open("xb") as f:
        f.write(KAYNAK.read_bytes())
    if "işlev sayi_sor(" in KAYNAK.read_text(encoding="utf-8"):
        return p   # yamalar ürüne girdi, kaynak adayın kendisi
    for ad in ("01-agac", "02-arama", "03-metin", "04-cocuk"):
        yama = YAMALAR / (ad + ".patch")
        subprocess.run(["git", "apply", "-p2", f"--directory={d}", yama], check=True)
    return p


def derle(p, derleyici=TOHUM):
    r = subprocess.run([derleyici, "--llvm", "--tahliye", p], capture_output=True)
    if r.returncode or r.stderr or r.stdout.count(b"\ndefine ") < 500:
        raise ValueError((p, r.returncode, r.stderr))
    return r.stdout


def bagla(d, ad, ir, hizli=False):
    ll = d / (ad + ".ll")
    ll.write_bytes(ir)
    ikili = d / ad
    ek = ["-O2", "-flto", ll, "build/kdl_runtime_lto.o"] if hizli else [
        "-O0", ll, "build/kdl_runtime_lto.ll"]
    subprocess.run(["clang", *ek, "-o", ikili], check=True)
    return ikili
