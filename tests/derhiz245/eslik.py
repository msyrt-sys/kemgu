"""Depoda izlenen KEMGU kaynaklarını iki bağımsız ikiliyle karşılaştır."""
from collections import Counter
from pathlib import Path
import os
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter_ns

from olc import girdiler

ESKI = Path("build/codegen")


def sonuc(ikili, args):
    p = subprocess.run([ikili, "--llvm", *args], capture_output=True, timeout=60)
    if (p.returncode not in (0, 1) or
            (not p.returncode and not p.stdout.startswith(b"target triple")) or
            (p.returncode and not p.stderr)):
        raise ValueError((ikili, args, p.returncode, p.stderr[:160]))
    return p.returncode, p.stdout, p.stderr


def ayni(a, b, ad):
    for i, alan in enumerate(("çıkış", "IR", "tanı")):
        if a[i] != b[i]:
            raise ValueError((ad, alan))


def eslik(yeni):
    if ESKI.samefile(yeni) or ESKI.read_bytes() == yeni.read_bytes():
        raise ValueError("Aynı ikili")
    dosyalar = subprocess.check_output(["git", "ls-files", "-z", "--", "*.kem"]).split(b"\0")
    yollar = [os.fsdecode(a) for a in dosyalar if a]
    if not yollar or len(yollar) != len(set(yollar)):
        raise ValueError("Kaynak listesi")
    for mim in ("konak", "arm64", "x86_64-none"):
        ek = [] if mim == "konak" else ["--mimari", mim]
        say = Counter()
        for i, yol in enumerate(yollar, 1):
            if not Path(yol).is_file():
                raise FileNotFoundError(yol)
            args = [*ek, yol]
            a = sonuc(ESKI, args)
            b = sonuc(yeni, args)
            ayni(a, b, args)
            say[a[0]] += 1
            if i % 500 == 0:
                print(mim, i, flush=True)
        if not (say[0] and say[1]):
            raise ValueError(say)
        print(mim, len(yollar), say[0], "aynı IR", say[1], "aynı ret", flush=True)


def sure(d, yeni):
    for ad, args in girdiler(d).items():
        a = sonuc(ESKI, args)
        ayni(a, sonuc(yeni, args), ad)
        for i in range(6):
            for x in ((ESKI, yeni) if i % 2 == 0 else (yeni, ESKI)):
                # Popen.wait(timeout=...) POSIX'te 50 ms'ye varan aralıklarla
                # yoklar. Süreyi doğrudan bekleyerek, RSS'yi ayrı süreçte al.
                bas = perf_counter_ns()
                subprocess.run([x, "--llvm", *args], stdout=subprocess.DEVNULL, check=True)
                gecen = perf_counter_ns() - bas
                subprocess.run(["/usr/bin/time", "-o", d/"rss", "-f", "%M",
                                x, "--llvm", *args], stdout=subprocess.DEVNULL,
                               check=True)
                rss = int((d/"rss").read_text(encoding="ascii"))
                if rss <= 0:
                    raise ValueError((ad, x, rss))
                print(ad, x.name, i, gecen, rss, flush=True)


if __name__ == "__main__":
    yeni = Path(sys.argv[1])
    if sys.argv[2:] == ["--sure"]:
        with TemporaryDirectory(dir="build", prefix="sure245-") as tmp:
            sure(Path(tmp), yeni)
    else:
        eslik(yeni)
