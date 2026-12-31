"""Kökten sinirli.sh içinde çalıştırılır. Geçici ikililer aynı girdi dosyasını okur."""
import argparse
import os
from pathlib import Path
import re
import subprocess as sp
import sys
import tempfile

from model import BOYLAR, ISLER, beklenen, ornek, paket

KOK = Path(__file__).resolve().parent
CC = ["clang", "-Wno-override-module"]
ALAN = ("komut", "ns", "KiB", "ayırma")


def kos(*komut):
    return sp.check_output(komut, encoding="utf-8", timeout=40)


def yaz(p, s):
    p.write_text(s, encoding="utf-8", newline="")


def oku(p):
    return p.read_text(encoding="utf-8")


def sayac(ll):
    # En iyilenmiş LLVM temel bloklarında son komuttan önce say.
    # switch kolları, etiketler ve açıklamalar komut değildir.
    satirlar = []
    govde = False
    adet = 0
    for satir in oku(ll).splitlines():
        s = satir.strip()
        if s.startswith("define "):
            govde = True
        elif s == "}":
            if adet:
                raise ValueError((ll, s, adet))
            govde = False
        elif govde and re.match(r"^  [a-z%]", satir):
            adet += 1
            if s.split()[0] in ("br", "ret", "switch", "unreachable", "indirectbr"):
                satirlar.append(f"  call void @say286_ir(i32 {adet})")
                adet = 0
        # Yan etkili sayaç çağrısı eklendi. Eski salt okuma bilgisi artık geçersiz.
        if s.startswith("attributes "):
            satir = re.sub(r"memory\([^)]*\)|\b(nosync|nofree|speculatable)\b", "", satir)
        satirlar.append(satir)
    satirlar.append("declare void @say286_ir(i32)")
    hedef = ll.with_suffix(".say.ll")
    yaz(hedef, "\n".join(satirlar)+"\n")
    return hedef


def kaynak(d, ad, degisim=None):
    # Taban ve bozma kopyalarını yerel adla içe aktar. Güncel kol doğrudan depodan.
    s = oku(KOK/"isler.kem.in")
    for modul, metin in (degisim or {}).items():
        isim = ad + modul
        yaz(d/(isim+".kem"), metin)
        if s.count("stdlib::"+modul+"::") != 1:
            raise ValueError(modul)
        s = s.replace("stdlib::"+modul+"::", isim+"::")
    p = d/(ad+".kem")
    yaz(p, s)
    kos("build/kemgu", "--check", p)
    ll = p.with_suffix(".ll")
    yaz(ll, kos("build/kemgu", "--llvm", p))
    return ll


def hazirla(d, olcum):
    kos(*CC, "-Iruntime", "-O3", "-std=c11", "-c", KOK/"kos.c", "-o", d/"kos.o")
    # Çalışma zamanını da ayrı birim olarak aynı LLVM sayacına sok.
    rt = d/"rt.ll"
    kos(*CC, "-std=c11", "-O3", "-S", "-emit-llvm", "runtime/kdl_runtime.c", "-o", rt)
    kos(*CC, "-O0", "-c", sayac(rt), "-o", d/"say.o")
    if olcum:
        kos(*CC, "-O3", "-std=c11", "-c", "runtime/kdl_runtime.c", "-o", d/"rt.o")
        kos(*CC, "-std=c11", "-O0", "-finstrument-functions", "-c",
            "runtime/kdl_runtime.c", "-o", d/"ayir.o")


def derle(d, ad, olcum, degisim=None):
    f = KOK/"karsilik.c" if ad == "C" else kaynak(d, ad, degisim)
    ll = d/(ad+".opt.ll")
    kos(*CC, *(["-Iruntime", "-std=c11"] if ad == "C" else []), "-O3", "-S", "-emit-llvm", f, "-o", ll)
    kollar = {}
    if olcum:
        kos(*CC, "-O3", "-c", f, *(["-Iruntime", "-std=c11"] if ad == "C" else []), "-o", d/(ad+".o"))
    for kip in (["say", "rt", "ayir"] if olcum else ["say"]):
        exe = d/(ad+"."+kip)
        say = kip == "say"
        kos(*CC, "-O0" if say else "-O3", sayac(ll) if say else d/(ad+".o"),
            d/"kos.o", d/(kip+".o"), "-lm", "-o", exe)
        kollar[kip] = exe
    return kollar


class Fark(ValueError):
    pass


def dene(ikili, ad, x, p, tur=0):
    no = ISLER.index(ad)
    girdi = ikili.parent/"veri"
    girdi.write_bytes(paket(x))
    hedef = paket(beklenen(ad, x, p))
    r = sp.run([ikili, str(no), str(tur), girdi, str(p)], check=True, capture_output=True, timeout=8)
    if r.stdout != hedef:
        raise Fark((ikili.name, ad, len(x), hedef[:60], r.stdout[:60]))
    komut, ns, kb, ayir = map(int, r.stderr.split())
    if (tur and min(ns, kb) <= 0) or (ikili.suffix == ".say" and komut <= 0):
        raise ValueError((ad, r.stderr))
    return komut, ns, kb, ayir


def olc(kol, ad, x, p, tur):
    komut = dene(kol["say"], ad, x, p)[0]
    ns = dene(kol["rt"], ad, x, p, tur)[1]
    kb = dene(kol["rt"], ad, x, p)[2]
    ayir = dene(kol["ayir"], ad, x, p)[3]
    return komut, ns, kb, ayir


def tablo(d, tur, kollar, isler):
    cpu = max(os.sched_getaffinity(0))
    os.sched_setaffinity(0, {cpu})
    print("CPU", cpu, "tekrar", tur, "yük", os.getloadavg(), file=sys.stderr)
    print("iş", "boy", "n", *(f"{k}_{a}" for k in kollar for a in ALAN), sep="\t")
    for i, ad in enumerate(isler):
        for j, n in enumerate(BOYLAR):
            x, p = ornek(ad, n)
            sira = list(kollar)
            k = (i+j) % len(sira)
            sonuc = {a: olc(kollar[a], ad, x, p, tur) for a in sira[k:]+sira[:k]}
            boy = len(paket(x)) if isinstance(x, str) else len(x)
            print(ad, j, boy, *(v for a in kollar for v in sonuc[a]), sep="\t", flush=True)


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("--tur", type=int, default=31)
    a.add_argument("--taban")
    a.add_argument("isler", nargs="*")
    args = a.parse_args()
    with tempfile.TemporaryDirectory(dir="build", prefix="olc286-") as td:
        d = Path(td)
        hazirla(d, True)
        kollar = {}
        if args.taban:
            eski = {m: kos("git", "show", f"{args.taban}:stdlib/{m}.kem")
                    for m in ("metin", "dizi", "dosya", "eslem", "json")}
            kollar["T"] = derle(d, "T", True, eski)
        for k in ("K", "C"):
            kollar[k] = derle(d, k, True)
        tablo(d, args.tur, kollar, args.isler or ISLER)
