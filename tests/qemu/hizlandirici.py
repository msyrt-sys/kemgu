"""QEMU başlatıcısının mimari, KVM erişimi ve aygıt matrisi için ortak seçimi."""
import argparse
import os
from pathlib import Path
import platform
import shutil
import sys

MIMARILER = {"arm64": "aarch64", "aarch64": "aarch64", "amd64": "x86_64", "x86_64": "x86_64"}


def sec(konuk, istek="auto", *, uname=platform.uname, kvm="/dev/kvm", access=os.access):
    genel = os.environ.get("KEMGU_HIZLANDIRICI", "auto")
    if genel not in ("auto", "tcg") or istek not in ("auto", "tcg", "kvm"):
        raise ValueError(f"geçersiz hızlandırıcı: {genel}/{istek}")
    if "tcg" in (genel, istek):
        return "tcg"
    konak = uname()
    uygun = (konak.system == "Linux"
             and MIMARILER.get(konak.machine.lower()) == MIMARILER[konuk]
             and access(kvm, os.R_OK | os.W_OK))
    if istek == "kvm" and not uygun:
        raise ValueError(f"KVM istendi: Linux {konuk} ve okunabilir/yazılabilir /dev/kvm gerekli")
    return "kvm" if uygun else "tcg"


def esik(konuk, tcg, *, kvm=None):
    """Ölçülmüş bir KVM eşiği varsa kullan, aksi halde mevcut eşiği koru."""
    hiz = sec(konuk)
    return hiz, kvm if hiz == "kvm" and kvm is not None else tcg


def deger(secenekler, *adlar):
    return next((deger for ad, deger in zip(secenekler, secenekler[1:]) if ad in adlar), None)


def onbellek(ham):
    """Konuğun FLUSH isteği konak diskinde fsync olmasın.

    Taze görüntünün ilk fsync'i yavaş konakta saniyeler sürüyor, konuk bekleme sınırlarını aşıyordu. Süreç öldürülse de
    yazılanlar konak sayfa önbelleğinde kalır; yalnız konağın kendisi çökerse yiter. Kendi önbellek kipini seçen, hata
    enjekte eden (blkdebug), yazmaları (blklogwrites) ve ağ üzerinden (nbd) kaydeden sürücüler olduğu gibi kalır.
    FLUSH'ın süresini ölçen sınama KEMGU_KONUK_FLUSH=gercek verir.
    """
    args = list(ham)
    if os.environ.get("KEMGU_KONUK_FLUSH") == "gercek":
        return args
    for i, ad in enumerate(args[:-1]):
        if ad == "-drive" and not any(x in args[i+1] for x in ("cache", "blkdebug", "blklogwrites", "nbd", "readonly=on")):
            args[i+1] += ",cache=unsafe"
    return args


def ayarla(konuk, ham):
    """Mevcut model ve TCG seçeneklerini kendi kiplerinde koru."""
    cpu = deger(ham, "-cpu")
    eski = deger(ham, "-accel")
    makine = deger(ham, "-M", "-machine") or "varsayılan"
    # ARM matrisinin açık seçimi ve eski Cortex-A72 tarifleri gözlem kapsamının parçası.
    # x86 qtest CPU yürütmez. 'max' ve onun özellik matrisi TCG'ye özgüdür.
    if konuk == "aarch64" and eski:
        istek = eski.split(",")[0]
    elif ({"-qtest", "-icount"}.intersection(ham) or
          (cpu and cpu.split(",")[0] in ("max", "cortex-a72"))):
        istek = "tcg"
    else:
        istek = "auto"
    hiz = sec(konuk, istek)
    args = onbellek(ham)
    if eski:
        args[args.index("-accel") + 1] = eski if eski.split(",")[0] == hiz else hiz
    else:
        args[:0] = ["-accel", hiz]
    if cpu == "host" and hiz == "tcg":
        args[args.index("-cpu") + 1] = "cortex-a72" if konuk == "aarch64" else "qemu64"
    if hiz == "kvm" and cpu is None:
        args[:0] = ["-cpu", "host"]
    if hiz == "kvm" and makine == "virt":
        args[args.index(makine)] = "virt,gic-version=3"
    return hiz, args


def calistir(konuk, args):
    program = f"qemu-system-{konuk}"
    sarmal = Path(__file__).resolve().with_name("sarmal")
    yollar = (p for p in os.get_exec_path()
              if not Path(p).resolve().is_relative_to(sarmal))
    qemu = shutil.which(program, path=os.pathsep.join(yollar))
    if not qemu:
        raise FileNotFoundError(f"{program} bulunamadı")
    if not args or {"-help", "--help", "-version", "--version", "help"}.intersection(args):
        os.execv(qemu, [qemu, *args])
    hiz, args = ayarla(konuk, args)
    makine = deger(args, "-M", "-machine") or "varsayılan"
    cpu = deger(args, "-cpu") or "varsayılan"
    satir = f"{konuk}\t{hiz}\t{makine}\t{cpu}\n"
    if kayit := os.environ.get("KEMGU_QEMU_KAYDI"):
        yol = Path(kayit)
        yol.parent.mkdir(parents=True, exist_ok=True)
        with yol.open("ab", buffering=0) as f:
            f.write(satir.encode("utf-8"))
    else:
        print(f"QEMU {konuk} {hiz} makine={makine} cpu={cpu}", file=sys.stderr, flush=True)
    os.execv(qemu, [qemu, *args])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--sec", action="store_true", help="Yalnız kullanılabilir hızlandırıcıyı yaz")
    p.add_argument("konuk", choices=("x86_64", "aarch64"))
    p.add_argument("args", nargs=argparse.REMAINDER)
    a = p.parse_args()
    try:
        if a.sec:
            print(sec(a.konuk))
        else:
            calistir(a.konuk, a.args)
    except (OSError, ValueError) as hata:
        p.exit(1, f"QEMU başlatıcı: {hata}\n")
