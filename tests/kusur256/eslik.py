"""İki ayrı ikiliyi aynı izlenen kaynaklar üzerinde karşılaştır. Kısa kapıdan bağımsız."""
from collections import Counter
from pathlib import Path
import subprocess
import sys


def kos(cg, kip, yol):
    p = subprocess.run([cg, kip, yol], capture_output=True, timeout=180)
    if p.returncode not in (0, 1):
        raise RuntimeError((cg, kip, yol, p.returncode, p.stderr[:200]))
    if not p.returncode and not p.stdout.startswith(b"OK:" if kip == "--check" else b"target triple"):
        raise RuntimeError((cg, kip, yol, "çıktı eksik"))
    return p.returncode, p.stdout, p.stderr


def eslik(eski, yeni):
    if Path(eski).samefile(yeni):
        raise ValueError("İki bağımsız ikili gerekli")
    yollar = subprocess.check_output(["git", "ls-files", "-z", "--", "*.kem"]).decode().split("\0")[:-1]
    say = Counter()
    for i, yol in enumerate(yollar, 1):
        a, b = [kos(cg, "--check", yol) for cg in (eski, yeni)]
        if a[0] != b[0]:
            raise ValueError(f"{yol} kabul farkı {a[0]} → {b[0]}")
        say["ret" if a[0] else "kabul"] += 1
        if a != b:
            say["tanı"] += 1
            print("Tanı farkı", yol, flush=True)
        if not a[0]:
            x, y = [kos(cg, "--llvm", yol) for cg in (eski, yeni)]
            if x != y:
                raise ValueError(f"{yol} LLVM farkı {x[0]} → {y[0]}")
            say["üretim reddi" if x[0] else "aynı IR"] += 1
            if x[0]:
                print("İki üretici de reddetti", yol, x[2][:120], flush=True)
        if i % 500 == 0:
            print(i, dict(say), flush=True)
    if not all(say[k] for k in ("kabul", "ret", "aynı IR")):
        raise ValueError("Eşlik ölçümü eksik")
    print(f"EŞLİK {len(yollar)} dosya, 0 kabul/ret farkı", dict(say))


if __name__ == "__main__":
    eslik(*sys.argv[1:])
