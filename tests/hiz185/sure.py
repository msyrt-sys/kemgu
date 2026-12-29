"""Gözlem aracı. Yedi ayrı süreç, her biri en çok beş saniye."""
from pathlib import Path
import os
import re
import subprocess as sp
import tempfile

from kapi import KOK, oku

TABAN = "372d8f525"
SAAT = """
işlev bas185() {}
işlev bit185() {}
"""


def derle(td, ad, kod):
    kem, ll, exe = [td / (ad + "." + uz) for uz in ("kem", "ll", "exe")]
    kem.write_text(SAAT+kod, encoding="utf-8", newline="")
    ir = sp.check_output(["build/kemgu", "--llvm", kem], timeout=30).decode()
    # Yalnız iki boş gövdeyi dış saat çağrısına bağla.
    for isim in ("bas185", "bit185"):
        ir, n = re.subn(r"define void @"+isim+r"\(ptr %rho\) \{[^}]*\}",
                        "declare void @"+isim+"(ptr)", ir)
        if n != 1 or not re.search("call void @"+isim+r"\(", ir):
            raise ValueError(isim)
    ll.write_text(ir, encoding="utf-8", newline="")
    sp.run(["clang", "-O3", "-Wno-override-module", ll, KOK / "saat.c",
            "build/kdl_runtime.o", "-o", exe], check=True, timeout=30)
    return exe


def olc(exe, *arg):
    iz = []
    for _ in range(7):
        p = sp.run([exe, *map(str, arg)], capture_output=True, timeout=5, check=True)
        iz.append((p.stdout.strip(), [int(x) for x in p.stderr.splitlines()]))
    if len({x for x, _ in iz}) != 1 or not iz[0][1]:
        raise ValueError(exe)
    return iz[0][0], [min(z) for z in zip(*(y for _, y in iz), strict=True)]


def gorev(td):
    exe = derle(td, "ac", """
işlev main() -> tam32 {
    değişken i = 0;
    değişken s = 0;
    bas185();
    iken i < 128 {
        eşleş görev_başlat(|| i+1) {
            tamam(g) => { s = s + görev_birleştir(g); }
            hata(_) => { ver 1; }
        }
        i = i + 1;
    }
    bit185();
    yazdir_tam(s);
    ver 0;
}
""")
    sonuc, sure = olc(exe)
    if int(sonuc) != sum(range(1, 129)):
        raise ValueError(sonuc)
    print("Görev aç + katıl (ns)", sure[0]/128)


def esik(td):
    exe = derle(td, "esik", oku("stdlib/paralel.kem.in") + """
işlev main() -> tam32 {
    değişken n = metin_tam(arg_al(1)) olarak tam32;
    değişken pay = metin_tam(arg_al(2)) olarak tam32;
    değişken tur = metin_tam(arg_al(3)) olarak tam32;
    değişken a: Dizi<tam32> = dizi_olustur(n);
    değişken i = 0;
    iken i < n { dizi_ekle(a, i%37-12); i = i + 1; }
    bas185();
    değişken s = paralel_topla_dal(a, 17, tur, pay);
    bit185();
    bas185();
    değişken b = paralel_esle_dal(a, 17, tur, pay);
    bit185();
    yazdir_tam64(s);
    yazdir_tam64(paralel_indirge(b, 0, 0));
    ver 0;
}
""")
    for n, tur in [(4095, 512), (4096, 512), (16384, 128), (65536, 32), (32768, 512)]:
        k, t = olc(exe, n, 1, tur)
        p, u = olc(exe, n, 8, tur)
        if k != p or len(set(k.split())) != 1:
            raise ValueError((k, p))
        print("Eşik", n, tur, *t, *u)


def main():
    print("Yük", os.getloadavg())
    with tempfile.TemporaryDirectory(dir="build", prefix="sure185-") as d:
        td = Path(d)
        gorev(td)
        esik(td)


if __name__ == "__main__":
    main()
