"""Haritada ilk çağrı süresinden türetilen farklı tur sayılarını denetle."""
from pathlib import Path
import os
import statistics
import subprocess as sp
import tempfile

from olc import KOK, bagla, baslik, hazirla, oku, sinirla, yaz


def dene(d):
    ll = d/"lig.ll"
    yaz(ll, hazirla(d, "build/kemgu"))
    yaz(d/"isler.h", baslik(["dizi.harita"], False))
    # Aynı kurulum, aynı C işi ve aynı çıktı denetimi. İlk tur kalibrasyonu
    # yerine iki taraf da aynı sayıda çağrı ve aynı boyda tahsis yapar.
    s = oku(KOK/"olcu.c")
    kalip = "tur[k]=fmax(1,fmin(16000000/boy,100000/fmax(ns[k][0],1)));"
    assert s.count(kalip) == 1
    s = s.replace(kalip, 'tur[k]=atoi(getenv("TUR201"));')
    yaz(d/"es.c", s[:s.index("int main(")] + "int main(void){kos(isler[0],8192,0);}\n")
    exe = bagla(ll, d/"es.c", "-I"+str(d), "-I"+str(KOK))
    for tur in (4, 16, 64, 256, 1024):
        veriler = []
        for _ in range(11):
            satir = sp.check_output([exe], env=dict(os.environ, TUR201=str(tur)), timeout=10)
            veriler.append(tuple(map(float, satir.split()[2:4])))
        c, k = map(statistics.median, zip(*veriler))
        print(tur, c, k, round(100*c/k, 1))


if __name__ == "__main__":
    sinirla()
    os.sched_setaffinity(0, {max(os.sched_getaffinity(0))})
    with tempfile.TemporaryDirectory(dir="build") as td:
        dene(Path(td))
