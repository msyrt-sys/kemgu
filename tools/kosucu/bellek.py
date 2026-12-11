"""Koşucu make iş sayısını işlemci ve konuk belleği üst sınırlarından seçer."""
import argparse
import json
import os
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "kapi"))
from make_tarifleri import tarifleri_oku
from siniflar import KOK, dogrula

TABLO = Path(__file__).with_name("bellek.tsv")
MIB = 2**20
KONAK_YEDEK = 2048
IS_YEDEK = 1024


def tablo_oku(yol=TABLO):
    sonuc = {}
    for no, satir in enumerate(yol.read_text(encoding="utf-8").splitlines(), 1):
        if not satir or satir.startswith("#"):
            continue
        ad, mib, konuk = satir.split("\t")
        mib, konuk = int(mib), int(konuk)
        if ad in sonuc or not ad.startswith("calistir_") or mib <= 0 or konuk <= 0:
            raise ValueError(f"{yol}:{no}: geçersiz bellek satırı")
        sonuc[ad] = mib * konuk
    return sonuc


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


def sec(cpu, mem, misafirler, ust=None):
    if cpu < 1 or mem < 0 or (ust is not None and ust < 1):
        raise ValueError("iş sayısı ve bellek sınırları geçersiz")
    degerler = sorted(misafirler, reverse=True)
    azami = min(cpu, ust) if ust is not None else cpu
    toplam = KONAK_YEDEK
    is_sayisi = 0
    for konuk in (degerler + [0] * azami)[:azami]:
        toplam += konuk + IS_YEDEK
        if toplam > mem:
            break
        is_sayisi += 1
    if not is_sayisi:
        gereken = KONAK_YEDEK + IS_YEDEK + max(degerler, default=0)
        raise ValueError(f"koşucu belleği yetersiz: {mem} MiB var, bir iş için {gereken} MiB gerekli")
    return is_sayisi


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--olc", action="store_true")
    a = p.parse_args()
    if a.olc:
        cpu, mem = konak()
        print(json.dumps({"cpu": cpu, "kullanilabilir_mib": mem}))
        return
    siniflar = dogrula(tarifleri_oku(KOK))
    qemu = {k for k, s in siniflar.items() if s in ("x86-qemu", "arm-qemu")}
    mevcut = tablo_oku().keys()
    if mevcut != qemu:
        p.exit(1, f"QEMU bellek tablosu: eksik={sorted(qemu - mevcut)}, fazla={sorted(mevcut - qemu)}\n")
    print(f"QEMU BELLEK TABLOSU OK: {len(mevcut)} kapı")


if __name__ == "__main__":
    main()
