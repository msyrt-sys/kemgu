"""Yerel KEMGU araçları. Proje kodunu yalnız güvendiğiniz dizinlerde çalıştırın."""
import argparse
from pathlib import Path
import subprocess
import sys
import tempfile
from time import perf_counter_ns

from bicim import KEMGU, KOK

ARAC = Path(__file__).resolve().parent


def derle(kaynak, hedef):
    ir = hedef.with_suffix(".ll")
    with ir.open("wb") as cikti:
        subprocess.run([KEMGU, "--llvm", kaynak], cwd=KOK, check=True, stdout=cikti)
    subprocess.run(["clang", "-O0", "-fuse-ld=lld", ir, KOK / "build/kdl_runtime.o",
                    "-o", hedef], check=True)


def dene(kaynak, dizin):
    # Keşif ve çağrı gövdesi KEMGU'da. Konak, süreçleri ve tekdüze saati sağlar.
    bul = dizin / "bul"
    derle(ARAC / "dene.kem", bul)
    tablo = dizin / "belirtecler"
    veri = kaynak.read_bytes()
    tablo.write_bytes(subprocess.check_output([KEMGU, "--token"], input=veri))
    ana = subprocess.check_output([bul, kaynak, tablo])
    sinama = dizin / "sinama.kem"
    sinama.write_bytes(b"\n".join([veri, (ARAC / "esit.kem.in").read_bytes(), ana]))
    program = dizin / "kos"
    derle(sinama, program)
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
    p.add_argument("komut", choices=["dene"])
    p.add_argument("yol", type=Path)
    a = p.parse_args()
    with tempfile.TemporaryDirectory(dir=KOK / "build", prefix="arac222-") as td:
        return dene(a.yol.resolve(), Path(td))


if __name__ == "__main__":
    try:
        sys.exit(ana())
    except (OSError, ValueError, subprocess.CalledProcessError) as hata:
        sys.exit(f"Hata · {hata}")
