"""Tek çekirdekte dönüşümlü duvar süresi ve ayrı süreçlerde en yüksek RSS."""
import os
from pathlib import Path
import subprocess as sp
import sys
from tempfile import TemporaryDirectory
from time import perf_counter_ns

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dokum import girdiler, isler, metin
from eslik import ayni


def olc(d, ikili, ad, args, tekrar):
    cikti = [sp.run([x, *args], capture_output=True, check=True) for x in ikili]
    a, b = [(p.returncode, p.stdout, p.stderr) for p in cikti]
    ayni(a, b, ad)
    if not a[1].startswith(b"OK:" if args[0] == "--check" else b"target triple"):
        raise ValueError((ad, a[1][:80]))
    sure, rss = [[], []], [[], []]
    for i in range(tekrar):
        for k in (i % 2, 1 - i % 2):
            komut = [ikili[k], *args]
            bas = perf_counter_ns()
            sp.run(komut, stdout=sp.DEVNULL, check=True)
            sure[k].append(perf_counter_ns() - bas)
            if i < 6:
                sp.run(["/usr/bin/time", "-o", d/"rss", "-f", "%M", *komut],
                       stdout=sp.DEVNULL, check=True)
                rss[k].append(int(metin(d/"rss")))
    if min(rss[0] + rss[1]) <= 0:
        raise ValueError(ad)
    print(ad, tekrar, *map(min, sure), *map(max, rss), sep="\t", flush=True)


def maliyet(taban, aday, kaynak=None):
    if len(os.sched_getaffinity(0)) != 1 or taban.read_bytes() == aday.read_bytes():
        raise ValueError("Tek çekirdek ve iki ayrı derleyici gerekli")
    with TemporaryDirectory(dir="build", prefix="maliyet277-") as td:
        d = Path(td)
        print("girdi", "tekrar", "taban_ns", "aday_ns", "taban_KiB", "aday_KiB", sep="\t")
        if kaynak is None:
            from dokum import lig
            _, args = next(lig(d))
            for _ in range(3):
                olc(d, [taban, aday], "lig", ["--llvm", *args], 100)
                olc(d, [taban, aday], "check20", ["--check", *girdiler(d)["20"]], 100)
            return
        for ad, args in isler(d, kaynak):
            olc(d, [taban, aday], ad, ["--llvm", *args], 8)
        olc(d, [taban, aday], "check20", ["--check", *girdiler(d)["20"]], 100)


if __name__ == "__main__":
    maliyet(*map(Path, sys.argv[1:]))
