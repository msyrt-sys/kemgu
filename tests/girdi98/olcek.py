"""D — Ölçek: boyutu n olan geçerli programın denetimi ve IR üretimi n ile yaklaşık doğrusal büyümeli.

Duvar saati değil çocuğun CPU süresi ölçülür. n → 4n'de süre oranı eşiği aşarsa yeniden ölçülür (yük tek ölçümü
şişirir, karesel tarama hepsini). Doğrusal kod 4, karesel kod 16 kat verir.
"""
import os
import subprocess
import sys
from pathlib import Path

from sekiller import SEKILLER

ESIK = 9.0
TABAN = {"kardes-blok": 8000, "yapi": 6000, "cesit": 8000, "dizi-literal": 8000, "alan": 4000}
# Çıktının kendisi n²: her kol çeşidin bütün yük tiplerini `{i8, i32, ..}` olarak yazar.
OLCULMEZ = {("cesit-yuk", "--llvm")}


def cpu(kem, kip, yol):
    p = subprocess.Popen([kem, kip, yol], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    _, durum, r = os.wait4(p.pid, 0)
    p.returncode = os.waitstatus_to_exitcode(durum)
    if p.returncode:
        raise ValueError((str(yol), kip, p.returncode))
    return r.ru_utime + r.ru_stime


def oran(kem, kip, yollar):
    en = [9e9, 9e9]
    for _ in range(4):
        en = [min(e, cpu(kem, kip, y)) for e, y in zip(en, yollar)]
        if en[1] < ESIK * max(en[0], 0.004):
            break
    return en[1] / max(en[0], 0.004), en


def kos(kem, d, bildir, adlar=None):
    for ad in adlar or SEKILLER:
        n = TABAN.get(ad, 2000)
        yollar = [Path(d) / f"olcek{i}.kem" for i in (1, 4)]
        for y, k in zip(yollar, (1, 4)):
            y.write_text(SEKILLER[ad](n * k), encoding="utf-8")
        for kip in ("--check", "--llvm"):
            if (ad, kip) in OLCULMEZ:
                print(f"D · {ad} {kip} ölçülmedi: IR boyutu n²", flush=True)
                continue
            o, en = oran(kem, kip, yollar)
            print(f"D · {ad} {kip} n={n}→{4*n} {en[0]:.3f}→{en[1]:.3f} sn, {o:.1f} kat", flush=True)
            bildir(f"olcek-{ad}{kip[1:]}", "süre" if o >= ESIK else None)


def kisa(k):
    import tempfile
    from ortak import KEM
    with tempfile.TemporaryDirectory(dir="build") as d:
        kos(KEM, d, k.dene)


if __name__ == "__main__":   # olcek.py <derleyici> [şekil..]
    kotu = []
    os.makedirs("build/k", exist_ok=True)
    kos(Path(sys.argv[1]).resolve(), "build/k", lambda ad, b: b and kotu.append(ad), sys.argv[2:])
    print("DOĞRUSAL DEĞİL:", *kotu or ["yok"])
    sys.exit(bool(kotu))
