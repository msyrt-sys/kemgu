"""Yerel ya da OpenSSH üzerinden Linux konak kaynaklarını ölçer."""
import json
import os
from pathlib import Path
import platform

MIB = 2**20


def cgroup_dizinleri(proc, fs):
    try:
        satirlar = (proc / "self/cgroup").read_text(encoding="ascii").splitlines()
    except OSError:
        return
    for satir in satirlar:
        if satir.startswith("0::"):
            dizin = fs / satir[3:].lstrip("/")
            yield dizin
            for p in dizin.parents:
                if not p.is_relative_to(fs):
                    break
                yield p


def konak(proc=Path("/proc"), fs=Path("/sys/fs/cgroup")):
    try:
        cpu = len(os.sched_getaffinity(0))
    except AttributeError:
        cpu = os.cpu_count() or 1
    veri = (proc / "meminfo").read_text(encoding="ascii")
    mem = next(int(s.split()[1]) // 1024 for s in veri.splitlines() if s.startswith("MemAvailable:"))
    for d in cgroup_dizinleri(proc, fs):
        try:
            kota, periyot = (d / "cpu.max").read_text(encoding="ascii").split()
            if kota != "max":
                cpu = min(cpu, max(1, int(kota) // int(periyot)))
        except FileNotFoundError:
            pass
        try:
            sinir = (d / "memory.max").read_text(encoding="ascii").strip()
            if sinir != "max":
                kullanim = int((d / "memory.current").read_text(encoding="ascii"))
                mem = min(mem, max(0, (int(sinir) - kullanim) // MIB))
        except FileNotFoundError:
            pass
    return cpu, mem


if __name__ == "__main__":
    cpu, bellek = konak()
    print(json.dumps({"cpu": cpu, "kullanilabilir_mib": bellek,
                      "wsl": "microsoft" in platform.release().casefold()}))
