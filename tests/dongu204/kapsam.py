"""Değişen işlevlerde yalnız iki IR farkına izin ver. Tam tarama kısa kapı dışındadır."""
from collections import Counter
import re
import subprocess as sp
import sys

from lig import sinirla

TANIM = re.compile(rb'^define [^@\n]+@("[^"]+"|[^ (]+)\(.*?^}\n', re.M | re.S)
BOS = re.compile(rb'^  (%\d+) = icmp ne ptr (%\d+), null\n'
                 rb'  br i1 \1, label %(bb\d+), label %(bb\d+), !prof !905\n'
                 rb'\3:\n(?=  %\d+ = call i1 @kdl.gen\(ptr \2,)', re.M)


def sirala(g):
    # Yalnız SSA ve blok numaralarını tanım sırasına çevir.
    ad = re.findall(rb"^  (%\d+) = ", g, re.M)
    tablo = {k: b"%"+str(i).encode() for i, k in enumerate(ad)}
    blok = re.findall(rb"^(bb\d+):", g, re.M)
    tablo.update({k: b"bb"+str(i).encode() for i, k in enumerate(blok)})
    return re.sub(rb"%\d+\b|\bbb\d+\b", lambda m: tablo.get(m[0], m[0]), g)


def fark(a, b, say):
    assert TANIM.sub(b"", a) == TANIM.sub(b"", b)
    eski = list(TANIM.finditer(a))
    for x, y in zip(eski, TANIM.finditer(b), strict=True):
        if x[0] == y[0]:
            continue
        g = y[0]
        for m in BOS.finditer(g):
            # İlk genişlik sorusunu izleyen kapının yavaş koluna gitmeli.
            assert b", label %"+m[4]+b", !prof !905" in g[m.end():]
        g, bos = BOS.subn(b"", g)
        g, adim = re.subn(rb"add nsw i32 ", b"add i32 ", g)
        assert bos+adim and sirala(x[0]) == sirala(g), x[1]
        say.update(işlev=1, boş=bos, adım=adim)


def tara(ikili):
    yollar = sp.check_output(["git", "ls-files", "-z", "*.kem"]).decode().split("\0")[:-1]
    assert len(ikili) == 2 and len(yollar) > 5000
    for kip in (["--check"], ["--llvm"], ["--llvm", "--mimari", "arm64"],
                ["--llvm", "--mimari", "x86_64-none"]):
        say = Counter()
        for yol in yollar:
            a, b = [sp.run([i, *kip, yol], capture_output=True, timeout=90) for i in ikili]
            assert a.returncode == b.returncode in (0, 1) and a.stderr == b.stderr, (kip, yol)
            say[a.returncode] += 1
            if a.stdout != b.stdout:
                print("Fark", kip, yol, flush=True)
                assert kip == ["--llvm"] and not a.returncode
                fark(a.stdout, b.stdout, say)
                sp.run(["opt", "-passes=verify", "-disable-output", "-"], input=b.stdout,
                       timeout=45, check=True)
                say["dosya"] += 1
        print(kip, len(yollar), dict(say), flush=True)


if __name__ == "__main__":
    sinirla()
    tara(sys.argv[1:])
