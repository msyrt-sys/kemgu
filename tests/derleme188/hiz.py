"""Referans ve aday derleyicinin CPU süresi. Her ölçümde tam IR'ı karşılaştır."""
import argparse
import os
from pathlib import Path
from statistics import median
import subprocess
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, "tools/derleme")
from olcum188 import hazirla


def olc(derleyici, kaynak, ek, cikti):
    with cikti.open("w+b") as f:
        p = subprocess.Popen([derleyici, "--llvm", *ek, kaynak], stdout=f)
        _, durum, r = os.wait4(p.pid, 0)
        p.returncode = os.waitstatus_to_exitcode(durum)
        if p.returncode:
            raise RuntimeError(f"{derleyici} çıkışı {p.returncode}")
    return r.ru_utime + r.ru_stime


def ana():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("taban", type=Path)
    p.add_argument("aday", type=Path)
    p.add_argument("--cpu", type=int, default=max(os.sched_getaffinity(0)))
    a = p.parse_args()
    os.sched_setaffinity(0, {a.cpu})
    with TemporaryDirectory(dir="build", prefix="hiz188-") as tmp:
        d = Path(tmp)
        for ad in ("derleyici", "kabuk"):
            kaynak, ek, _, _ = hazirla(d, ad)
            sure = [[], []]
            yollar = [d / "a.ll", d / "b.ll"]
            for i in range(12):
                for j in (i % 2, 1 - i % 2):
                    sure[j].append(olc((a.taban, a.aday)[j], kaynak, ek, yollar[j]))
                if not yollar[0].stat().st_size or yollar[0].read_bytes() != yollar[1].read_bytes():
                    raise ValueError(f"{ad} IR farkı")
            oran = median(b / t for t, b in zip(*sure))
            print(ad, "CPU", a.cpu, "ortanca", *map(median, sure), "çift oranı", oran, flush=True)


if __name__ == "__main__":
    ana()
