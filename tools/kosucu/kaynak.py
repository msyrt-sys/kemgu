"""Yerel ya da OpenSSH üzerinden Linux konak kaynaklarını ölçer."""
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess

MIB = 2**20
LLVM_ARACLARI = ("clang", "llvm-config", "ld.lld")
TAM_TAKIM_HEDEFLERI = frozenset({"test_tumu", "test_tumu_olcum", "test_tumu_bolunmus", "test_tumu_hizli",
                               "_test_tumu_olcum", "_test_tumu_bolunmus", "_test_tumu_hizli"})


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


def baska_takim(kok, proc=Path("/proc")):
    if not proc.is_dir():
        return None
    for surec in proc.iterdir():
        if not surec.name.isdecimal():
            continue
        try:
            komut = os.fsdecode((surec / "cmdline").read_bytes()).split("\0")
            if Path(komut[0]).name not in {"make", "gmake"} or not TAM_TAKIM_HEDEFLERI.intersection(komut[1:]):
                continue
            agac = (surec / "cwd").readlink()
        except OSError:
            continue
        if agac != kok and (agac / "tools/kapi/siniflar.py").is_file():
            return agac
    return None


def yerel_is_sayisi(istenen, kok):
    diger_agac = baska_takim(kok)
    if diger_agac is None or istenen == 1:
        return istenen
    isler = max(1, istenen // 2)
    print(f"Başka KEMGU tam takımı çalışıyor ({diger_agac}): yerel işler {istenen} → {isler}", flush=True)
    return isler


QEMU_YOK = "yok"


def arac_surumu(ad):
    try:
        r = subprocess.run([ad, "--version"], check=True, capture_output=True, text=True, timeout=5)
        return r.stdout.splitlines()[0]
    except (OSError, IndexError, subprocess.SubprocessError) as hata:
        raise ValueError(f"{ad} --version okunamadı ({hata})") from hata


def llvm_ana_surumu(araclar):
    desenler = (r"\bclang version (\d+)\.", r"^(\d+)\.", r"\bLLD (\d+)\.")
    surumler = [re.search(desen, araclar[ad]) for ad, desen in zip(LLVM_ARACLARI, desenler, strict=True)]
    ana = {m[1] for m in surumler if m}
    if None in surumler or len(ana) != 1:
        raise ValueError("LLVM araçlarının ana sürümleri eşleşmiyor: "
                         + ", ".join(araclar[ad] for ad in LLVM_ARACLARI))
    return int(ana.pop())


def kvm_durumu(yol=Path("/dev/kvm")):
    import fcntl

    try:
        fd = os.open(yol, os.O_RDWR)
        try:
            # Linux KVM_GET_API_VERSION, argümansız API erişim denetimi.
            surum = fcntl.ioctl(fd, 0xAE00)
        finally:
            os.close(fd)
        return "hazır" if surum == 12 else f"bilinmeyen KVM API sürümü {surum}"
    except OSError as hata:
        return hata.strerror


def saglik(dizin, *, uzak=False, arm_tcg=False, tcg=False):
    cpu, bellek = konak()
    mimari = platform.machine().lower()
    if uzak and mimari != "x86_64":
        raise ValueError(f"koşucuda x86_64 konak gerekli, görülen {mimari}")
    adlar = ["make", *LLVM_ARACLARI, "qemu-system-x86_64"]
    if not uzak or arm_tcg:
        adlar.append("qemu-system-aarch64")
    araclar = {}
    for ad in adlar:
        try:
            araclar[ad] = arac_surumu(ad)
        except ValueError:
            # Yerel takımda QEMU isteğe bağlıdır: QEMU kapıları aracı bulamayınca kendilerini
            # bildirerek atlar (CI'da QEMU yok). Koşucu QEMU kapıları için vardır, orada zorunlu.
            if uzak or not ad.startswith("qemu-system-"):
                raise
            araclar[ad] = QEMU_YOK
    kvm = kvm_durumu()
    disk = shutil.disk_usage(dizin).free
    if not disk:
        raise ValueError(f"{dizin} altında boş disk alanı yok")
    kvm_gerekli = not tcg if uzak else mimari in {"arm64", "aarch64"}
    if kvm_gerekli and kvm != "hazır":
        raise ValueError(f"/dev/kvm gerekli ({kvm})")
    return {"cpu": cpu, "kullanilabilir_mib": bellek, "bos_disk_mib": disk // MIB, "kvm": kvm,
            "mimari": mimari, "wsl": "microsoft" in platform.release().casefold(),
            "llvm_ana": llvm_ana_surumu(araclar), "araclar": araclar}


def sagligi_yaz(yol, ad, bilgi):
    veri = json.dumps(bilgi, ensure_ascii=False)
    yol.write_text(veri + "\n", encoding="utf-8")
    print(f"Konak sağlık denetimi ({ad}): {veri}", flush=True)


if __name__ == "__main__":
    import argparse

    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--uzak", action="store_true")
    p.add_argument("--arm-tcg", action="store_true")
    p.add_argument("--tcg", action="store_true")
    a = p.parse_args()
    try:
        dizin = Path("/tmp") if a.uzak else Path.cwd()
        print(json.dumps(saglik(dizin, uzak=a.uzak, arm_tcg=a.arm_tcg, tcg=a.tcg)))
    except (OSError, ValueError) as hata:
        p.exit(1, f"Koşucu sağlık denetimi: {hata}\n")
