"""Kurulu modülleri dışarıdan çağır, sahiplik reddini ve her öğeyi denetle."""
from pathlib import Path
import subprocess as sp
import tempfile

from olc import derle, kos, oku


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


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(dir="build") as d:
        dene(Path(d))
