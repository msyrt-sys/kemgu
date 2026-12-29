"""Lig 198'in kapanışlı altkümesi. Deneyler yalnız geçici IR kopyasında."""
import os
from pathlib import Path
import re
import statistics
import subprocess as sp
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lig198"))
from lig import KOK, IS, bagla, baslik, govde, kimlik, oku, sec, sinirla, yaz

ISLER = [ad for ad in sec("dizi", ".") if "|" in IS[ad][0]]
assert len(ISLER) == 14


def hazirla(d, derleyici):
    yaz(d/"isler.h", baslik(ISLER, False))
    kem = d/"lig.kem"
    yaz(kem, govde("dizi", ISLER, False))
    return sp.check_output([derleyici, "--llvm", kem], timeout=30).decode()


def tanim(ir, ad):
    return re.search(r"^define [^\n]*?@" + re.escape(ad) + r"\(.*?^}", ir, re.S | re.M)[0]


def dene(ir, kip):
    for ad in ISLER:
        s = tanim(ir, kimlik(ad))
        hedef, = re.findall(r"call .*?@([\w$]+)\(.*\{ ptr, ptr \}", s)
        g = tanim(ir, hedef)
        if kip == "ac":
            ir = ir.replace(g, g.replace(") {", ") alwaysinline {", 1))
        elif kip == "ozel":
            yeni = hedef + ".tek"
            ir = ir.replace(s, s.replace("@"+hedef+"(", "@"+yeni+"("))
            ir += "\n" + g.replace("define ", "define internal ", 1).replace("@"+hedef+"(", "@"+yeni+"(") + "\n"
    return ir


def iyilestir(ll):
    return sp.check_output(["clang", "-Wno-override-module", "-O3", "-S",
                            "-emit-llvm", ll, "-o", "-"], timeout=30).decode()


def olc(d, kip, ir):
    ll = d/(kip+".ll")
    yaz(ll, ir)
    opt = iyilestir(ll)
    yaz(d/(kip+".O3.ll"), opt)
    exe = bagla(ll, KOK/"olcu.c", "-I"+str(d), "-I"+str(KOK))
    print(kip, sp.check_output(["size", exe]).decode().splitlines()[1], file=sys.stderr)
    t = {}
    for _ in range(3):
        for satir in sp.check_output([exe], timeout=30).decode().splitlines():
            ad, boy, c, k, _ = satir.split()
            t.setdefault((ad, boy), []).append((float(c), float(k)))
    assert len(t) == 42 and all(len(v) == 3 for v in t.values())
    for (ad, boy), v in t.items():
        c, k = map(statistics.median, zip(*v))
        print(kip, ad, boy, c, k, round(100*c/k, 1), sep="\t")


if __name__ == "__main__":
    sinirla()
    if hasattr(os, "sched_getaffinity"):
        os.sched_setaffinity(0, {max(os.sched_getaffinity(0))})
    with tempfile.TemporaryDirectory(dir="build") as td:
        d = Path(td)
        taban = hazirla(d, sys.argv[1])
        for kip in ("taban", "ac", "ozel"):
            olc(d, kip, dene(taban, kip))
        if len(sys.argv) > 2:
            olc(d, "yeni", hazirla(d, sys.argv[2]))
        if len(sys.argv) > 3:
            for ll in d.glob("*.O3.ll"):
                yaz(Path(sys.argv[3])/ll.name, oku(ll))
