"""Günlük programların kayıtlı Python sonuçlarını iki derleme kipinde doğrula."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

from ir_isaretle import isaretle

KÖK = Path("test/ornekler/gunluk122")
UZANTI = ".exe" if os.name == "nt" else ""
DERLEYİCİ = "build/kemgu" + UZANTI
KİPLER = ("O2", "ASan")
DURUMLAR = ("olağan", "uç", "büyük", "bozuk")
KAPSAM = ["systemd-run", "--quiet", "--user", "--scope", "-p", "MemoryMax=2G"]


def bellek():
    if sys.platform == "linux":
        for satır in Path("/proc/meminfo").read_text(encoding="utf-8").splitlines():
            if satır.startswith("MemAvailable:") and int(satır.split()[1]) < 10*1024**2:
                raise RuntimeError("Derleme için 10 GiB kullanılabilir bellek gerekli")


def derle(*komut):
    bellek()
    dönüş = subprocess.run(komut, capture_output=True, timeout=45)
    if dönüş.returncode:
        sys.stderr.buffer.write(dönüş.stdout + dönüş.stderr)
        dönüş.check_returncode()
    return dönüş.stdout


def karşılaştır(ad, kip, tip, örnek, ölçüm):
    _, kod, çıktı = örnek
    if ölçüm.returncode != kod or ölçüm.stdout != çıktı.encode() or ölçüm.stderr:
        raise ValueError(f"{ad}/{kip}/{tip} beklenen {kod} {çıktı[:140]!r}, "
                         f"ölçülen {ölçüm.returncode} {ölçüm.stdout[:180]!r} {ölçüm.stderr[:900]!r}")


def ek_havuz():
    sys.path.insert(0, str(KÖK))
    from ek import üret

    gruplar = {}
    for ad, hesap, istek in üret():
        gruplar.setdefault(ad, []).append((istek, str(hesap(istek)) + "\n"))
    return gruplar


def dene(dizin, geçici, kapsam, boz, ek):
    ad = dizin.name
    kaynak = dizin / "ana.kem"
    veri = json.loads((dizin / "ornek.json").read_text(encoding="utf-8"))
    if set(veri) != set(DURUMLAR) or len({x[0] for x in veri.values()}) != len(DURUMLAR):
        raise ValueError(f"{ad} eksik veya yinelenen girdi")
    satırlar = sum(len(p.read_text(encoding="utf-8").splitlines()) for p in dizin.glob("*.kem"))
    if not 150 <= satırlar <= 600:
        raise ValueError(f"{ad} satır sayısı {satırlar}")
    derle(DERLEYİCİ, "--check", kaynak)
    ir = derle(DERLEYİCİ, "--llvm", kaynak).decode()
    # IR yükleri de işaretli. Bilinen kapanış ortamı sızıntısını ayrı tut.
    ortam = dict(os.environ, ASAN_OPTIONS="detect_leaks=0:halt_on_error=1")
    görülen = set()
    for kip in KİPLER:
        yol = geçici / (ad + kip + ".ll")
        çalıştır = yol.with_suffix(".exe")
        asan = kip == "ASan"
        yol.write_text(isaretle(ir) if asan else ir, encoding="utf-8")
        seçenekler = (["-fsanitize=address", "-O1", geçici / "rt.o"] if asan
                      else ["-O2", "build/kdl_runtime.o"])
        derle("clang", yol, *seçenekler, "-pthread", "-lm", "-o", çalıştır)
        for tip in DURUMLAR:
            if boz == "atla" and kip == "O2" and tip == "uç":
                continue
            örnek = veri[tip]
            ölçüm = subprocess.run([*kapsam, çalıştır, örnek[0]], capture_output=True,
                                   env=ortam, timeout=10)
            if boz == "harf" and kip == "O2" and tip == "olağan":
                ölçüm.stdout = b"!" + ölçüm.stdout[1:]
            karşılaştır(ad, kip, tip, örnek, ölçüm)
            görülen.add((kip, tip))
        if ek:
            istekler, cevaplar = zip(*ek[ad])
            ölçüm = subprocess.run([*kapsam, çalıştır, *istekler], capture_output=True,
                                   env=ortam, timeout=20)
            karşılaştır(ad, kip, "ek", (None, 0, "".join(cevaplar)), ölçüm)
    eksik = {(k, t) for k in KİPLER for t in DURUMLAR} - görülen
    if eksik:
        raise ValueError(f"{ad} eksik koşum {eksik}")
    adet = len(görülen) + len(KİPLER)*len(ek.get(ad, []))
    print(ad, adet, "OK", flush=True)
    return adet


def main():
    baş = time.monotonic()
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--boz", choices=["atla", "harf"])
    p.add_argument("--ek", action="store_true", help="Sabit tohumlu çoklu istekleri de sına")
    a = p.parse_args()
    ek = ek_havuz() if a.ek else {}
    dizinler = sorted(x.parent for x in KÖK.glob("*/ana.kem"))
    if len(dizinler) != 30 or (a.ek and any(len(ek.get(d.name, ())) != 24 for d in dizinler)):
        raise ValueError("Program sayısı hatalı")
    subprocess.run([sys.executable, "-B", "-X", "utf8", KÖK / "kahin.py"], check=True)
    kapsam = KAPSAM if Path("/run/systemd/system").is_dir() else []
    with tempfile.TemporaryDirectory(dir="build", prefix="gunluk122-") as yer:
        geçici = Path(yer)
        derle("clang", "-O1", "-fsanitize=address", "-c", "runtime/kdl_runtime.c",
              "-o", geçici / "rt.o")
        toplam = sum(dene(d, geçici, kapsam, a.boz, ek) for d in dizinler)
    print(f"GÜNLÜK122 {len(dizinler)} program, {toplam} koşum, {time.monotonic()-baş:.2f} s")


if __name__ == "__main__":
    main()
