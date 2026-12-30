"""İki derleyicinin kabul kümesini ve IR baytlarını aynı dosya adlarıyla karşılaştır."""
from collections import Counter
from pathlib import Path
import subprocess
import sys


def derle(cg, yol, bayrak):
    p = subprocess.run([cg, "--llvm", *bayrak, yol], capture_output=True, timeout=30)
    if p.returncode not in (0, 1) or (not p.returncode and not p.stdout.startswith(b"target triple")):
        raise RuntimeError((cg, yol, bayrak, p.returncode, p.stderr[:200]))
    return p.returncode, p.stdout, p.stderr


def karsilastir(eski, yeni):
    for mim in ["konak", "arm64", "x86_64-none"]:
        for dizin, ek in [("test/cg_korpus", []), ("test/ornekler", []),
                          ("test/cg_korpus", ["--tip-atla"])]:
            say = Counter()
            bayrak = ek if mim == "konak" else [*ek, "--mimari", mim]
            for yol in sorted(Path(dizin).rglob("*.kem")):
                once = derle(eski, yol, bayrak)
                sonra = derle(yeni, yol, bayrak)
                if once != sonra:
                    raise ValueError(f"{yol} {mim} çıktı farkı, rc {once[0]} → {sonra[0]}")
                say[once[0]] += 1
            if not say[0]:
                raise ValueError(f"{mim} {dizin} başarılı derleme yok")
            print(f"{mim} {dizin} {ek} {say[0]} aynı IR, {say[1]} aynı ret", flush=True)


if __name__ == "__main__":
    karsilastir(*sys.argv[1:])
