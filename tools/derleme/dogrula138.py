"""Linux, 8 MiB yığın. İki derleyici de aynı çalışma ağacındaki dosyaları okur."""
from collections import Counter
import os
from pathlib import Path
import resource
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import monotonic

from olcum130 import bellek
from kapi import grafik
from olcum import yaz


def kos(x, arg, girdi=None):
    bellek()
    p = subprocess.run([x, *arg], input=girdi, capture_output=True, timeout=90)
    if p.returncode not in (0, 1) or not (p.stdout or p.stderr):
        raise ValueError((x, arg, p.returncode, p.stderr[:250]))
    return p.returncode, p.stdout, p.stderr


def esle(a, b, arg, girdi=None):
    v = kos(a, arg, girdi)
    w = kos(b, arg, girdi)
    if v != w:
        for ad, x, y in zip(("çıkış", "stdout", "stderr"), v, w):
            if x != y:
                if ad == "çıkış":
                    raise ValueError((arg, ad, x, y))
                i = next((i for i, (c, k) in enumerate(zip(x, y)) if c != k), min(len(x), len(y)))
                raise ValueError((arg, ad, i, x[i:i+100], y[i:i+100]))
    return v


def denetle(a, b):
    resource.setrlimit(resource.RLIMIT_STACK, (8 * 1024**2, resource.getrlimit(resource.RLIMIT_STACK)[1]))
    yollar = subprocess.check_output(["git", "ls-files", "-z", "*.kem"]).split(b"\0")[:-1]
    if not yollar or os.path.samefile(a, b):
        raise ValueError("iki ayrı derleyici ve dolu korpus gerekli")
    kipler = ("--check", "--checkdump", "--llvm")
    for kip in kipler:
        bas = monotonic()
        sonuc = Counter()
        hata_sayisi = 0
        for i, yol in enumerate(yollar, 1):
            rc, cik, hata = esle(a, b, [kip, os.fsdecode(yol)])
            if kip == "--checkdump" and (rc or not cik):
                raise ValueError((yol, rc, hata[:100]))
            hata_sayisi += int(bool(hata))
            sonuc[rc] += 1
            if i % 1000 == 0:
                print(kip, i, flush=True)
        print(kip, len(yollar), dict(sonuc), "stderr", hata_sayisi, round(monotonic()-bas, 2), "s", flush=True)
    with TemporaryDirectory(dir="build") as td:
        for ad in ("zincir", "çağrı", "elmas", "yelpaze", "ortak", "büyük", "yıldız"):
            yol = yaz(Path(td) / ad, grafik(ad, 400))
            for kip in kipler:
                rc, cik, hata = esle(a, b, [kip, yol])
                if rc or hata or not cik:
                    raise ValueError((ad, kip, rc, hata[:200]))
            print(ad, "400, 3 kip OK", flush=True)
    # Kaynak okuma ve yol normalleştirme köşeleri, iki tahliye eşiği.
    for esik in ("0", "1073741824"):
        os.environ["KEMGU_TAHLIYE_ESIK"] = esik
        for g in ("işlev main() -> tam32 { ver 1; }", "işlev main() -> tam32 { ver doğru; }", "işlev ("):
            for ek in ([], ["-"], ["--tip-atla", "-"]):
                esle(a, b, ["--llvm", *ek], b"\xef\xbb\xbf" + g.encode())
        for p in ("build/", f"build/yok-{os.getpid()}.kem", "test/moduller/zincir.kem"):
            esle(a, b, ["--llvm", p])
    print("8 MiB · 2 eşik × 12 ek karşılaştırma OK")


if __name__ == "__main__":
    denetle(*sys.argv[1:])
