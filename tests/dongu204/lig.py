"""Ölçüm dizinine iki hedefin IR'ını, standart çıktıya süreleri yaz."""
import os
from pathlib import Path
import re
import statistics
import subprocess as sp
import sys

from bicimler import ISLER, baslik, kaynak

KOK = Path(__file__).resolve().parent
sys.path.insert(0, str(KOK.parent/"hiz195"))
from ortak import sinirla, oku
from kapi import sayac


def yaz(yol, s):
    yol.write_text(s, encoding="utf-8", newline="")


def govde(ir, ad):
    return re.search(r"^define [^\n]*?@d204_"+ad+r"\(.*?^}", ir, re.M | re.S)[0]


def vektor(g):
    # Yavaş kopyadaki tek yapı kopyası da vektör yükü üretebilir.
    bloklar = re.findall(r"^vector\.body[^:\n]*:.*?(?=^\S|\Z)", g, re.M | re.S)
    return any(re.search(r"(?:load|store) <\d+ x ", b) for b in bloklar)


def kur(d, derleyici):
    d.mkdir(exist_ok=True)
    yaz(d/"isler.h", baslik())
    yaz(d/"lig.kem", kaynak())
    ll = d/"lig.ll"
    ll.write_bytes(sp.check_output([derleyici, "--llvm", d/"lig.kem"], timeout=20))
    sonuc = []
    for mim in ("aarch64", "x86_64"):
        yol = d/(mim+".ll")
        sp.run(["clang", "-target", mim+"-linux-gnu", "-Wno-override-module", "-O3",
                "-S", "-emit-llvm", ll, "-o", yol], timeout=25, check=True)
        ir = oku(yol)
        sonuc.append({x.ad: govde(ir, x.ad) for x in ISLER})
    return sonuc


def kos(d, prova=False):
    ll = sayac(d/"aarch64.ll") if prova else d/"lig.ll"
    exe = d/"olcu"
    sp.run(["clang", "-O3", "-fwrapv", "-I"+str(d), KOK/"olcu.c", ll, "build/kdl_runtime.o",
            "-lm", "-o", exe], check=True, timeout=30)
    satir = sp.check_output([exe, *(["prova"] if prova else [])], timeout=90, text=True)
    return [s.split() for s in satir.splitlines()]


def olc(d, derleyici):
    arm, x86 = kur(d, derleyici)
    sonuc = {}
    for ad, n, c, k, _ in kos(d):
        sonuc.setdefault((ad, int(n)), []).append((float(c), float(k)))
    assert len(sonuc) == len(ISLER)*6
    print("biçim", "öğe", "C_ns", "K_ns", "yüzde", "ARM_SIMD", "x86_SIMD", sep="\t")
    for (ad, n), t in sonuc.items():
        assert len(t) == 9
        c, k = map(statistics.median, zip(*t))
        print(ad, n, round(c, 3), round(k, 3), round(100*c/k, 2),
              int(vektor(arm[ad])), int(vektor(x86[ad])), sep="\t")


if __name__ == "__main__":
    sinirla()
    os.sched_setaffinity(0, {max(os.sched_getaffinity(0))})
    olc(Path(sys.argv[2]), sys.argv[1])
