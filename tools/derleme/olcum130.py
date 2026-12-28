"""Dalga 130, Linux. Depo kökünde 2 GiB kapsam içinde çalıştırılır."""
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, "test/modulhiz130")
from olcum import AILE, SAYAC, aile, kur, say, yaz


def bellek():
    for satir in Path("/proc/meminfo").read_text(encoding="utf-8").splitlines():
        if satir.startswith("MemAvailable:") and int(satir.split()[1]) >= 10 * 1024**2:
            return
    raise RuntimeError("10 GiB kullanılabilir bellek gerekli")


def programlar():
    std = []
    for b in subprocess.check_output(["git", "ls-files", "-z", "*.kem"]).split(b"\0")[:-1]:
        p = Path(os.fsdecode(b))
        s = p.read_bytes()
        if not re.search("(?m)^\\s*işlev\\s+main\\s*\\(".encode(), s):
            continue
        if re.search(rb"(?m)^\s*(?:genel\s+)?kullan\s+stdlib::", s):
            std.append((len(s), p))
        if p.is_relative_to("test/ornekler/gunluk122"):
            yield "günlük", p
        if p.is_relative_to("tests/drivers") and p.name.endswith("_test.kem"):
            yield "sürücü", p
    for _, yol in sorted(std, reverse=True)[:5]:
        yield "stdlib", yol


def kos(x, arg, d):
    bellek()
    with (d / "son").open("w+b") as cik, (d / "hata").open("w+b") as hata:
        p = subprocess.Popen([x, *arg], stdout=cik, stderr=hata)
        _, durum, r = os.wait4(p.pid, 0)
        p.returncode = os.waitstatus_to_exitcode(durum)
        cik.seek(0)
        hata.seek(0)
        return (p.returncode, cik.read(), hata.read()), round(1e6*(r.ru_utime+r.ru_stime)), r.ru_maxrss


def olc(d, x, gercek):
    print("aile", "girdi", *SAYAC, "yük_us", "süreç_us", "cpu_us", "rss_KiB", "tanı", sep="\t")
    if gercek:
        grup = [(ad, yol, yol) for ad, yol in programlar()]
    else:
        grup = [(ad, n, yaz(d / ad / str(n), aile(ad, n)))
                for ad in AILE for n in (25, 50, 100, 200, 400)]
    for ad, etiket, yol in grup:
        arg = ["--checkdump", yol]
        (rc, cik, hata), cpu, rss = kos("build/codegen", arg, d)
        (rc2, cik2, hata2), _, _ = kos(x, arg, d)
        if rc or rc2 or not cik or cik != cik2 or hata or (not gercek and cik != b"OK\n"):
            raise ValueError((yol, rc, rc2, cik[:100], hata[:100], hata2[:100]))
        v = say(hata2)
        if v[3] != v[5]:
            raise ValueError(("taban her aktarımda imza hazırlamalı", v))
        print(ad, etiket, *v[:5], *v[-2:], cpu, rss, cik.split()[0].decode(), sep="\t", flush=True)


if __name__ == "__main__":
    bellek()
    with TemporaryDirectory(dir="build/oneri") as td:
        d = Path(td)
        x = Path(sys.argv[2]) if len(sys.argv) > 2 else kur(d, Path("build/codegen.ll"), True)
        olc(d, x, {"aile": False, "gerçek": True}[sys.argv[1]])
