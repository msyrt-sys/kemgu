"""Linux'ta tek çekirdekte, sıra değiştirerek CPU ve tepe RSS ölç."""

import os
import subprocess
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory

from dilsinama110_ortak import SINIR, derle, oku
from dilsinama110_program import c_derle
from stdlib113 import kaynak

CPU = min(os.sched_getaffinity(0))


def olc(d, x, *args):
    yol = d / "sure"
    yol.unlink(missing_ok=True)
    cmd = [SINIR, "taskset", "-c", str(CPU), d / "sure_c", yol, x, *args]
    sonuc = subprocess.run(cmd, capture_output=True, timeout=180, check=True)
    return sonuc.stdout, tuple(map(int, oku(yol).split()))


def karsilastir(d, ad, surumler, tur=5, dosya=None):
    ham = {k: [] for k in surumler}
    ilk = None
    for i in range(tur):
        for k in (reversed(surumler) if i % 2 else surumler):
            if dosya:
                dosya.unlink(missing_ok=True)
            out, sayi = olc(d, *surumler[k])
            sonuc = (out, dosya.read_bytes() if dosya else None)
            if ilk is None:
                ilk = sonuc
            if sonuc != ilk:
                raise ValueError((ad, k, i, out[:100]))
            ham[k].append(sayi)
    return [median(s) for k in ham for s in zip(*ham[k])]


ISLER = {
    "bol_metin": "dizi_boyut(@bol_metin(s, a))",
    "say": "@say(s, a)",
    "indeks": "konum(@indeks(s, a))",
    "son_indeks": "konum(@son_indeks(s, a))",
    "bul_tum": "dizi_boyut(@bul_tum(s, a))",
    "kacisla": "metin_uzunluk(@kacisla(s))",
}


def program():
    bolum = ""
    for ad, ifade in ISLER.items():
        bolum += f'    eğer metin_esit(kip, "{ad}") {{ ver {ifade}; }}\n'
    return """
işlev konum(v: seçimlik<tam32>) -> tam32 {
    eşleş v { değer(i) => { ver i; } hiç => { ver 0 - 1; } }
    ver 0;
}
işlev ölç(kip: metin, s: metin, a: metin, d: Dizi<dtam8>) -> tam32 {
""" + bolum + """
    eğer metin_esit(kip, "dizin") {
        eşleş @dizin_listele(arg_al(4)) {
            tamam(x) => { ver dizi_boyut(x); }
            hata(e) => { ver 0 - 1; }
        }
    }
    değişken h = dosya_ac(arg_al(5), "yazma");
    değişken iyi = @bayt_yaz_hepsi(h, d);
    eğer iyi ve bosalt_kapat(h) { ver dizi_boyut(d); }
    ver 0 - 1;
}
işlev main() -> tam32 {
    değişken kip = arg_al(1);
    değişken s = dosya_oku(arg_al(2));
    değişken a = ",";
    eğer metin_esit(kip, "indeks") { a = "!"; }
    değişken d: Dizi<dtam8> = [];
    eğer metin_esit(kip, "yaz") {
        eşleş ikili_oku(arg_al(2)) { tamam(v) => { d = v; } hata(e) => { ver 1; } }
    }
    değişken n = metin_tam(arg_al(3)) olarak tam32;
    değişken t = 0;
    iken n > 0 {
        değişken y = ölç(kip, s, a, d);
        eğer y < 0 { ver 2; }
        t = t + y;
        n = n - 1;
    }
    yazdir_tam(t);
    ver 0;
}
"""


def ana():
    with TemporaryDirectory(dir="build", prefix="ol113-") as td:
        d = Path(td)
        c_derle(d, "sure")
        akim = d / "akim"
        subprocess.run(["clang", "-O2", "-Itest/programlar110", "test/stdlib/dalga113/akim.c",
                        "build/kdl_runtime.o", "-lm", "-lpthread", "-o", akim], check=True)
        g = d / "akim.dat"
        g.write_bytes(bytes(range(256))*262144 + b"son")
        print("akım (bayt, toplu, fread tek)", *karsilastir(
            d, "akim", {k: [akim, g, k] for k in ("bayt", "toplu", "tek")}, 3), flush=True)
        adlar = d / "adlar"
        adlar.mkdir()
        for i in range(1600):
            (adlar / f"test-{i:08}").touch()
        x = [derle(d, kaynak() + program().replace("@", on), on+"ana") for on in ("eski_", "")]
        g, son = d / "g", d / "son"
        print("iş\teski_us\teski_KiB\tyeni_us\tyeni_KiB")
        for ad in [*ISLER, "dizin", "yaz", "ikili"]:
            kip = "yaz" if ad == "ikili" else ad
            g.write_bytes({"yaz": b"a"*4194304, "ikili": bytes(range(256))*16384}.get(
                ad, b'abcd,efgh,"ijk,\t'*2048 + b"!"))
            tur = {"bol_metin": 200, "kacisla": 80, "dizin": 100, "yaz": 3}.get(kip, 750)
            isler = {i: [p, kip, g, str(tur), adlar, son] for i, p in enumerate(x)}
            sonuc = karsilastir(d, ad, isler, dosya=son if kip == "yaz" else None)
            if kip == "yaz" and son.read_bytes() != g.read_bytes():
                raise ValueError(ad)
            print(ad, *sonuc, sep="\t", flush=True)


if __name__ == "__main__":
    ana()
