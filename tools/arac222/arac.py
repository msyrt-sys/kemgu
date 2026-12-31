"""Yerel KEMGU araçları. Proje kodunu yalnız güvendiğiniz dizinlerde çalıştırın."""
import argparse
import os
import shutil
from pathlib import Path
import subprocess
import sys
import tempfile
from time import perf_counter_ns

import paket
from bagla import bagla
from bicim import KEMGU, KOK

ARAC = Path(__file__).resolve().parent


def derle(kaynak, hedef, kok=KOK, kayit=None):
    ir = hedef.with_suffix(".ll")
    with ir.open("wb") as cikti:
        subprocess.run([KEMGU, "--llvm", kaynak], cwd=kok, check=True, stdout=cikti)
    bagla(ir, hedef, kayit)


def kosucu_kaynagi():
    kalip = (ARAC / "dene.kem.in").read_bytes()
    yardimci = (ARAC / "esit.kem.in").read_bytes()
    if kalip.count(b"@KARSILASTIRICI@") != 1 or b'"##' in yardimci:
        raise ValueError("Geçersiz sınama şablonu")
    return kalip.replace(b"@KARSILASTIRICI@", yardimci)


def dene(kaynak, dizin):
    # Keşif ve çağrı gövdesi KEMGU'da. Konak, süreçleri ve tekdüze saati sağlar.
    bul = dizin / "bul"
    uretici = dizin / "arac222-uret.kem"
    uretici.write_bytes(kosucu_kaynagi())
    derle(uretici, bul, kayit=KOK / "build/arac222-bul.bin")
    tablo = dizin / "belirtecler"
    veri = kaynak.read_bytes()
    tablo.write_bytes(subprocess.check_output([KEMGU, "--token"], input=veri))
    ana = subprocess.check_output([bul, kaynak, tablo])
    sinama = dizin / "arac222-sinama.kem"
    sinama.write_bytes(veri + b"\n" + ana)
    program = dizin / "kos"
    derle(sinama, program, kaynak.parent, KOK / "build/arac222-kos.bin")
    adlar = subprocess.check_output([program], timeout=10).decode().splitlines()
    if not adlar or len(set(adlar)) != len(adlar):
        raise ValueError("Boş veya yinelenen sınama listesi")
    hata = 0
    for ad in adlar:
        bas = perf_counter_ns()
        try:
            rc = subprocess.run([program, ad], timeout=30).returncode
        except subprocess.TimeoutExpired:
            print("Sınama zaman aşımı", ad)
            rc = 124
        sure = perf_counter_ns() - bas
        hata += rc != 0
        print("GEÇTİ" if rc == 0 else f"KALDI ({rc})", ad, sure, "ns", flush=True)
    print(len(adlar), "sınama,", hata, "hata")
    return int(hata > 0)


def ana():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("komut", choices=["yeni", "ekle", "derle", "dene"])
    p.add_argument("yol", type=Path)
    p.add_argument("yerel", nargs="?")
    a = p.parse_args()
    if (a.komut == "ekle") != bool(a.yerel):
        p.error("ekle PROJE YEREL_KLASÖR")
    kok = a.yol.resolve()
    if a.komut == "yeni":
        return paket.yeni(kok, kok.name)
    if a.komut == "ekle":
        if ":" in a.yerel or a.yerel.startswith(("//", "\\")):
            p.error("Yalnız yerel klasör belirtin")
        return paket.ekle(kok, Path(a.yerel).resolve())
    with tempfile.TemporaryDirectory(dir=KOK / "build", prefix="arac222-") as td:
        dizin = Path(td)
        if a.komut == "dene" and kok.is_file():
            return dene(kok, dizin)
        ad = paket.hazirla(kok, dizin)
        if a.komut == "dene":
            return dene(kok / "sinama.kem", dizin)
        ana = dizin / "arac222-ana.kem"
        shutil.copyfile(kok / "ana.kem", ana)
        hedef = kok / "build"
        hedef.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=hedef) as gecici:
            program = Path(gecici) / "program"
            derle(ana, program, dizin, hedef / ".arac222-ana.bin")
            os.replace(program, hedef / ad)
        print("Derlendi", hedef / ad)


if __name__ == "__main__":
    try:
        sys.exit(ana())
    except (OSError, ValueError, subprocess.CalledProcessError) as hata:
        sys.exit(f"Hata · {hata}")
