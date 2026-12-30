"""Ayrı süreçlerde duvar süresi. Çıktı uyuşmadan süre yayımlanmaz."""
import os
from pathlib import Path
import re
import subprocess as sp
import tempfile

DIZIN = Path(__file__).resolve().parent
SINIR = Path.home() / "sinirli.sh"
PAY = (1, 2, 4, 8, 16)


def oku(yol):
    return (DIZIN / yol).read_text(encoding="utf-8")


def kos(exe, *args, **kw):
    komut = [exe, *map(str, args)]
    if SINIR.is_file():
        komut = [SINIR, *komut]
    p = sp.run(komut, capture_output=True, timeout=45, **kw)
    if p.returncode:
        raise RuntimeError((komut, p.returncode, p.stdout[-200:], p.stderr[-500:]))
    return p


def derle(td, ad, kod, saat=True, donustur=None, ek=()):
    kem, ll, exe = [td / (ad + uz) for uz in (".kem", ".ll", ".exe")]
    if saat:
        kod = "işlev bas185() {}\nişlev bit185() {}\n" + kod
    kem.write_text(kod, encoding="utf-8", newline="")
    ir = sp.check_output(["build/kemgu", "--llvm", kem], timeout=60).decode()
    if saat:
        for isim in ("bas185", "bit185"):
            ir, n = re.subn(r"define (?:internal )?void @"+isim+r"\(ptr %rho\) \{[^}]*\}",
                            "declare void @"+isim+"(ptr)", ir)
            if n != 1 or "call void @"+isim+"(" not in ir:
                raise ValueError(isim)
        ek = [*ek, "tests/hiz185/saat.c"]
    if donustur:
        ir = donustur(ir)
    ll.write_text(ir, encoding="utf-8", newline="")
    sp.run(["clang", "-O3", "-Wno-override-module", ll, *ek,
            "build/kdl_runtime.o", "-o", exe], check=True, timeout=60)
    return exe


def olc(exe, *args, tekrar=7):
    iz = []
    for _ in range(tekrar):
        p = kos("taskset", "-c", os.environ.get("ISLEMCI216", "5-9,15-19"), exe, *args)
        iz.append((p.stdout, list(map(int, p.stderr.splitlines()))))
    if len({x for x, _ in iz}) != 1 or not iz[0][1]:
        raise ValueError((exe, iz))
    return iz[0][0], [min(z) for z in zip(*(y for _, y in iz), strict=True)]


def bedel(td):
    kod = """kullan stdlib::temel::denetli::{ panikle };
işlev ac(p: tam32) -> tam32 {
    eğer p <= 0 { ver 0; }
    eşleş görev_başlat(|| 1) {
        tamam(g) => {
            değişken s = ac(p-1);
            ver s + görev_birleştir(g);
        }
        hata(_) => { ver -1; }
    }
}
"""
    for tip, ad, oku_x, artir, ilk, bitir in [
        ("tam32", "sayi", "x", "x = x+1;", "değişken x = 0;", "x = -1;"),
        ("Dizi<tam32>", "dizi", "x[0]", "x[0] = x[0]+1;",
         """değişken x: Dizi<tam32> = dizi_olustur(16384);
        iken dizi_boyut(x) < 16384 { dizi_ekle(x, 0); }""", "x[0] = -1;")
    ]:
        kod += (oku("bedel.kem.in").replace("TIP", tip).replace("OKU", oku_x)
                .replace("ARTIR", artir).replace("ILK", ilk).replace("BITIR", bitir)
                .replace("yanitla", ad+"_yanitla").replace("kur(", ad+"_kur("))
    exe = derle(td, "bedel", kod + """
işlev main() -> tam32 {
    değişken p = metin_tam(arg_al(1)) olarak tam32;
    değişken s = 0;
    değişken i = 0;
    bas185();
    iken i < 16 { s = s + ac(p); i = i + 1; }
    bit185();
    yazdir_tam(s);
    değişken a: kanal<tam32> = kanal_oluştur(p);
    değişken b: kanal<tam32> = kanal_oluştur(p);
    yazdir_tam(sayi_kur(p, p, a, b));
    değişken c: kanal<Dizi<tam32>> = kanal_oluştur(p);
    değişken d: kanal<Dizi<tam32>> = kanal_oluştur(p);
    yazdir_tam(dizi_kur(p, p, c, d));
    ver 0;
}
""")
    print("görev aç+katıl/ns sayı/ns 64KiB/ns")
    for p in PAY:
        out, (a, b, c) = olc(exe, p)
        if list(map(int, out.split())) != [16*p, 258*p, 258*p]:
            raise ValueError((p, out))
        print(p, round(a/(16*p)), round(b/(256*p)), round(c/(256*p)), flush=True)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(dir="build") as td:
        bedel(Path(td))
