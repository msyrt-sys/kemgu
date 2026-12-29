"""Eşlik, panik sırası ve tek taraflı IR bozmaları."""
import os
from pathlib import Path
import random
import re
import resource
import signal
import struct
import subprocess as sp
import sys
import tempfile

from lig import KOK, sinirla, yaz

DENEY = KOK/"deney.kem.in"


def derle(d, ir, asan=False):
    ll, exe = d/"deney.ll", d/"deney"
    ek = ["build/kdl_runtime.o"]
    if asan:
        ir, adet = re.subn(r"^(define .*?\)) (.*)\{$", r"\1 \2sanitize_address {", ir, flags=re.M)
        assert adet >= 6 and "define i32 @atla204(ptr %rho, ptr %a0, i32 %a1) sanitize_address" in ir
        ek = ["-fsanitize=address,undefined", "-fno-sanitize-recover=all",
              "-fno-omit-frame-pointer", "runtime/kdl_runtime.c"]
    yaz(ll, ir)
    sp.run(["clang", "-O3", "-Iruntime", ll, KOK/"eslik.c", *ek, "-lm", "-o", exe],
           timeout=60, check=True)
    return exe


def kos(exe, *ek):
    return sp.run([exe, *ek], timeout=30, capture_output=True,
                  env=dict(os.environ, ASAN_OPTIONS="hard_rss_limit_mb=1536:detect_leaks=1"))


def dene(d, ikili, asan=False):
    ir = sp.check_output([ikili, "--llvm", DENEY], text=True, timeout=15)
    exe = derle(d, ir, asan)
    p = kos(exe)
    assert (p.returncode, p.stdout, p.stderr) == (0, "100000 eşlik geçti\n".encode(), b""), p
    # İlk geçersiz çift indis ve o ana kadar gerçekten yazılmış değerler.
    for n in random.Random(204).sample(range(62), 12):
        p = kos(exe, str(n))
        i = n+n%2
        iz = struct.pack("=64I", *(j+1 if j<i and j%2==0 else 0 for j in range(64)))
        hata = f"PANIK: dizi sınır ihlali (i={i}, boyut={n})\n".encode()
        assert (p.returncode, p.stdout, p.stderr) == (-signal.SIGABRT, iz, hata), p
    print("100000 eşlik, 12 panik ve öncesindeki yazmalar geçti", ikili, "ASan", asan)
    return ir


def yapi(ir):
    def govde(ad):
        return re.search(r"^define i32 @"+ad+r"204\(.*?^}", ir, re.M | re.S)[0]

    for ad in ("atla", "izle", "aktar"):
        g = govde(ad)
        m = re.search(r"(%\d+) = icmp ne ptr (%\d+), null\n  br i1 \1, label %(bb\d+), "
                      r"label %(bb\d+), !prof !905\n\3:\n  %\d+ = call i1 @kdl.gen\(ptr \2,", g)
        if not m or f", label %{m[4]}, !prof !905" not in g[m.end():]:
            return "boş başlık"
        if ad != "aktar":
            hiz, eski = g.split("\n"+m[4]+":")
            if not re.search(r"icmp sle i64 %\d+, 2147483647", hiz):
                return "son adım"
            if hiz.count("add nsw i32") != 1 or not re.search(r"add nsw i32 %\d+, 2", hiz):
                return "sayaç"
            if "nsw" in eski or "@kdl.al.i32" not in eski:
                return "yavaş yol"
    for ad in ("bagla", "buyut", "degis"):
        if "nsw" in govde(ad) or re.search(r"icmp ne ptr %\d+, null", govde(ad)):
            return "değişen dizi"
    return "uygun"


def boz(d, ir):
    assert yapi(ir) == "uygun", yapi(ir)
    for ad, a, b in [
        ("boş başlık", "icmp ne ptr", "icmp eq ptr"),
        ("son adım", "icmp sle i64", "icmp sge i64"),
        ("sayaç", "add nsw i32", "add i32"),
        ("yavaş yol", "add i32 %", "add nsw i32 %"),
        ("eşlik", "add nsw i32", "add i32"),
    ]:
        g = re.search(r"^define i32 @atla204\(.*?^}", ir, re.M | re.S)[0]
        if ad == "yavaş yol":
            a, = re.findall(r"add i32 %\d+, 2\n", g)
            b = a.replace("add ", "add nsw ")
        if ad == "eşlik":
            a, = re.findall(r"add nsw i32 %\d+, 2\n", g)
            b = a.replace("2\n", "3\n").replace(" nsw", "")
        assert ir.count(g)==1 and a in g
        bozuk = ir.replace(g, g.replace(a, b, 1))
        if ad == "eşlik":
            p = kos(derle(d, bozuk))
            assert p.returncode == 3 and p.stderr.startswith(b"FARK adim "), p
        else:
            sp.run(["clang", "-x", "ir", "-c", "-", "-o", d/"bozuk.o"],
                   input=bozuk.encode(), check=True, timeout=15)
            assert yapi(bozuk) == ad, (ad, yapi(bozuk))
        print("Bozma yakalandı", ad)


if __name__ == "__main__":
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    asan = "--asan" in sys.argv
    if not asan:
        sinirla()
    with tempfile.TemporaryDirectory(dir="build") as td:
        dene(Path(td), sys.argv[1], asan)
