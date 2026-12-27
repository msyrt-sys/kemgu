"""Dalga 98'in n ve 4n derlemeleri aynı çekirdekte çalışsın."""

import os
from pathlib import Path
import sys


def hiz(i):
    try:
        return int(Path(f"/sys/devices/system/cpu/cpu{i}/cpufreq/cpuinfo_max_freq").read_text(encoding="ascii"))
    except (OSError, ValueError):
        return 0


if __name__ == "__main__":
    # wait4 CPU süresi farklı çekirdeklerin işlem hızını eşitlemez.
    izin = sorted(os.sched_getaffinity(0))
    cpu = max(izin, key=hiz)
    os.sched_setaffinity(0, {cpu})
    print(f"GİRDİ98 · CPU {cpu}", flush=True)
    os.execv(sys.executable, [sys.executable, "-B", "-X", "utf8", "tests/girdi98/kapi.py"])
