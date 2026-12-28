"""Linux, depo kökü. Sayaçsız iki derleyiciyi aynı çekirdekte dönüşümlü çalıştır."""
from pathlib import Path
import os
import re
import subprocess
import sys
from tempfile import TemporaryDirectory

from olcum130 import bellek, programlar
from olcum import aile, yaz

sys.path.insert(0, "test/yukleyici138")
from girdi import birlestir


def girdiler(d):
    yield "kabuk", birlestir(d), ["--mimari", "x86_64-none"]
    yield "çekirdek", birlestir(d, False), ["--mimari", "arm64"]
    for tur, yol in programlar():
        if tur == "stdlib":
            yield yol.stem, yol, []
    buyuk = []
    for b in subprocess.check_output(["git", "ls-files", "-z", "*.kem"]).split(b"\0")[:-1]:
        p = Path(os.fsdecode(b))
        s = p.read_bytes()
        if (re.search(rb"(?m)^\s*(?:genel\s+)?kullan\s+\w+", s)
                and re.search(r"(?m)^\s*(?:genel\s+)?işlev\s+main\s*\(".encode(), s)
                and p.name not in ("kem_os.kem", "kem_os_x86_kabuk.kem")):
            buyuk.append((len(s), p))
    for _, p in sorted(buyuk, reverse=True)[:5]:
        yield p.stem, p, []
    yield "sıfır", yaz(d / "sifir", {"ana": "işlev main() -> tam32 { ver 0; }\n"}), []
    yield "tek", yaz(d / "tek", aile("yelpaze", 1)), []
    for ad in ("yelpaze", "ortak", "yıldız"):
        yield ad, yaz(d / ad, aile(ad, 400)), []


def olc(x, arg, d):
    bellek()
    with (d / "cik").open("w+b") as cik, (d / "hata").open("w+b") as hata:
        arac = d / "olc"
        pid = os.posix_spawn(arac, [arac, x, *arg], os.environ, file_actions=[
            (os.POSIX_SPAWN_DUP2, cik.fileno(), 1), (os.POSIX_SPAWN_DUP2, hata.fileno(), 2)])
        _, rc, _ = os.wait4(pid, 0)
        cik.seek(0)
        hata.seek(0)
        hata, ayrac, olcum = hata.read().rpartition(b"\nM138 ")
        if not ayrac:
            raise ValueError((rc, olcum[:200]))
        cpu, rss = map(int, olcum.split())
        return (os.waitstatus_to_exitcode(rc), cik.read(), hata), cpu, rss


def cift(a, b, cpu, n, secim=".*"):
    os.sched_setaffinity(0, {int(cpu)})
    print("girdi", "kip", "tur", "aday", "cpu_us", "rss_KiB", "rc", "eşit", sep="\t")
    with TemporaryDirectory(dir="build") as td:
        d = Path(td)
        bellek()
        subprocess.run(["cc", "-O2", "-Wall", "-Wextra", "test/yukleyici138/olc.c",
                        "-o", d / "olc"], check=True)
        grup = [g for g in girdiler(d) if re.fullmatch(secim, g[0])]
        if not grup:
            raise ValueError(secim)
        for i in range(int(n)):
            for ad, yol, ek in grup:
                for kip in ("--check", "--llvm"):
                    once = None
                    for j in (i % 2, 1 - i % 2):
                        v, cpu_us, rss = olc((a, b)[j], [kip, *ek, yol], d)
                        if v[0] not in (0, 1) or not any(v[1:]):
                            raise ValueError((ad, kip, v[0], v[2][:200]))
                        esit = "-" if once is None else int(once == v)
                        print(ad, kip, i, j, cpu_us, rss, v[0], esit, sep="\t", flush=True)
                        once = v


if __name__ == "__main__":
    cift(*sys.argv[1:])
