"""Kısa kapının dışında iki derleyiciyi aynı izlenen kaynaklarla karşılaştır."""
from collections import Counter
from pathlib import Path
import re
import subprocess as sp
import sys


def kos(cg, kip, yol, *ek):
    p = sp.run([cg, kip, *ek, yol], capture_output=True, timeout=180)
    if p.returncode not in (0, 1) or not (p.stdout or p.stderr):
        raise ValueError((cg, kip, yol, p.returncode))
    if not p.returncode and kip == "--llvm" and not p.stdout.startswith(b"target triple"):
        raise ValueError(("Eksik IR", cg, yol))
    return p.returncode, p.stdout, p.stderr


def eslik(eski, yeni):
    if Path(eski).read_bytes() == Path(yeni).read_bytes():
        raise ValueError("İki farklı derleyici gerekli")
    yollar = sp.check_output(["git", "ls-files", "-z", "--", "*.kem"]).decode().split("\0")[:-1]
    say = Counter()
    for yol in yollar:
        a, b = (kos(cg, "--check", yol) for cg in (eski, yeni))
        if a[:2] != b[:2]:
            raise ValueError(("Ön yüz", yol))
        if a[0]:
            say["ret"] += 1
            if kos(eski, "--checkdump", yol) != kos(yeni, "--checkdump", yol):
                raise ValueError(("Tanı kodu veya konumu", yol))
            if a != b:
                if re.sub(rb"^  Not: (?!T012 .* eksik \().*\r?\n", b"", b[2], flags=re.M) != a[2]:
                    raise ValueError(("Not dışında değişiklik", yol))
                say["not"] += 1
            continue
        say["kabul"] += 1
        a, b = (kos(cg, "--llvm", yol) for cg in (eski, yeni))
        if a == b:
            say["üretim reddi" if a[0] else "aynı IR"] += 1
            if a[0]:
                print("RET", yol, flush=True)
            continue
        # Var olan iç tanımları veya başvuru yerlerini normalleştirme.
        if a[0] or b[0] or a[2] != b[2]:
            raise ValueError(("Üretim", yol))
        satir = a[1].splitlines(keepends=True)
        adet = 0
        for i, (x, y) in enumerate(zip(satir, b[1].splitlines(keepends=True), strict=True)):
            if x != y:
                if (not re.match(rb"define [^@]+ @lambda_\d+\(", x) or
                        y != x.replace(b"define ", b"define internal ", 1)):
                    raise ValueError((yol, i + 1, x[:160], y[:160]))
                adet += 1
        for hedef in ("arm64", "x86_64-none"):
            x, y = (kos(cg, "--llvm", yol, "--mimari", hedef) for cg in (eski, yeni))
            if x[0] or x != y:
                raise ValueError(("Çıplak hedef", hedef, yol))
        print("IR", yol, adet, sep="\t", flush=True)
        say["değişen IR"] += 1
        say["kapanış"] += adet
    if not all(say[x] for x in ("ret", "kabul", "not", "aynı IR", "kapanış")):
        raise ValueError(say)
    print("EŞLİK", len(yollar), dict(say))


if __name__ == "__main__":
    eslik(*sys.argv[1:])
