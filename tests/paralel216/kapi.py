"""Kurulu modülleri dışarıdan çağır, sahiplik reddini ve her öğeyi denetle."""
from pathlib import Path
import subprocess as sp
import tempfile
import os
import sys
import re

from olc import DIZIN, derle, kos, oku


def dene(td):
    for ad in ("gruplu", "paralel"):
        kod = f"kullan stdlib::{ad}::*;\n" + oku(f"../../test/stdlib/test_{ad}.kem")
        kos(derle(td, ad, kod, False))
    red = td / "red.kem"
    red.write_text(oku("red.kem.in"), encoding="utf-8", newline="")
    p = sp.run(["build/kemgu", "--check", red], capture_output=True, timeout=30)
    if p.returncode != 1 or b"[L002]" not in p.stderr + p.stdout:
        raise ValueError(("Dizi yakalayan kapanış", p))
    kod = """kullan stdlib::paralel::*;
işlev main() -> tam32 {
    değişken a: Dizi<tam32> = [];
    iken dizi_boyut(a) < 262145 {
        değişken i = dizi_boyut(a);
        dizi_ekle(a, i*1664525 + 1013904223);
    }
    a[0] = -2147483647-1;
    a[1] = 2147483647;
    a[2] = a[1];
    için x: sirala(a, metin_tam(arg_al(1)) olarak tam32) { yazdir_tam(x); }
    ver 0;
}
"""
    exe = derle(td, "sira", kod, False)
    bekle = sorted([-2**31, 2**31-1, 2**31-1] + [
        (i*1664525+1013904223+2**31) % 2**32-2**31 for i in range(3, 262145)])
    for p in (1, 2, 4, 8, 16):
        if list(map(int, kos(exe, p).stdout.split())) != bekle:
            raise ValueError(("sıralama", p))
    print("PARALEL216 OK · gruplu, 48 dizi, L002, 5 sıralama")



def sayac(ir):
    for eski, yeni in [("gorev_basla_kapanis", "ac"), ("gorev_birlestir", "katil"),
                       ("kanal_al", "al"), ("kanal_gonder", "gonder")]:
        ad = "@kdl_" + eski + "("
        if ir.count(ad) < 2:
            raise ValueError(ad)
        ir = ir.replace(ad, "@" + yeni + "216(")
    return ir


def havuz(td):
    exe = derle(td, "havuz", oku("havuz.kem.in"), False, sayac, [DIZIN / "havuz.c"])
    for n, sinir, acilan, adet in [(8191, 3, 0, 0), (8192, 3, 1, 16), (16384, 3, 3, 32),
                                  (16384, 0, 0, 32), (16384, 1, 1, 32)]:
        p = kos(exe, n, env=dict(os.environ, RED216=str(sinir)))
        bekle = [acilan, acilan, 2*adet + (acilan+1 if adet else 0)]
        if list(map(int, p.stderr.split())) != bekle:
            raise ValueError((n, sinir, p.stderr, bekle))
    if sys.platform.startswith("linux"):
        p = kos(exe, 16384, env=dict(os.environ, UYKU216="1"))
        sure, *say = map(int, p.stderr.split())
        if not 0 <= sure < 10000000 or say != [3, 3, 68]:
            raise ValueError(p.stderr)
        print("Boş kanalda 100 ms içinde işçi CPU (ns)", sure)
    print("HAVUZ216 OK · eşik, açma, birleştirme, tam ve kısmi ret")


def ornekler(td):
    md = oku("../../docs/drivers/codex216_kullanim.md")
    bloklar = re.findall(r"```kemgu\n(.*?)```\n```cikti\n(.*?)```", md, re.S)
    if len(bloklar) != 2:
        raise ValueError("Örnek sayısı")
    for i, (kod, bekle) in enumerate(bloklar):
        p = kos(derle(td, f"ornek{i}", kod, False))
        if p.stdout.decode().splitlines() != bekle.splitlines():
            raise ValueError(("Örnek çıktısı", i, p.stdout))
    print("ÖRNEK216 OK · 2 program")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(dir="build") as d:
        dene(Path(d))
        havuz(Path(d))
        ornekler(Path(d))
