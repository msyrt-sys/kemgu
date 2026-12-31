"""İşlerin büyüklük, sıraya duyarlı özet ve toplamını karşılaştır."""
from pathlib import Path
import json
import subprocess as sp
import sys
import tempfile

from olc import DIZIN, derle, oku, olc

ISLER = [("Mandelbrot", 512*384), ("Matris", 1024**2), ("Sıralama", 2**20),
         ("N-cisim", 8192), ("Sözcük", 131072), ("JSON", 32768),
         ("Satır-sözcük", 131072), ("Satır-JSON", 32768), ("Büyük-sıralama", 2**24)]


def girdiler(td):
    metin = [" ".join(("kuzey", "  guney", "bati ", "dogu")[(i+j)%4]
                      for j in range(i*2)) for i in range(16)]
    dizi = [json.dumps([(i*17+j*23)%193-97 for j in range(i+1)],
                       separators=(",", ":")) for i in range(16)]
    h = "#define SATIR 16\n"
    k = "işlev satir(i: tam32, tur: tam32) -> metin {\n"
    for ad, satirlar in (("metinler", metin), ("diziler", dizi)):
        h += "static const char *const "+ad+"[]={"+",".join(map(json.dumps, satirlar))+"};\n"
        k += "    eğer tur == "+("4" if ad == "metinler" else "5")+" {\n"
        for j, satir in enumerate(satirlar):
            k += f'        eğer i%16 == {j} {{ ver "{satir}"; }}\n'
        k += "    }\n"
    (td / "satir.h").write_text(h, encoding="utf-8", newline="")
    return k+'    ver "";\n}\n'


def kiyas(td, sec):
    kem = derle(td, "kem", girdiler(td)+oku("kiyas.kem.in"))
    komut = ["gcc", "-std=c11", "-O3", "-fwrapv", "-I", td, DIZIN / "kiyas.c",
             "tests/hiz185/saat.c"]
    sp.run([*komut, "-o", td / "c"], check=True)
    kip = [("C", td / "c", 1)]
    dene = sp.run(["gcc", "-fopenmp", "-x", "c", "-", "-o", td / "omp"],
                  input=b"#include <omp.h>\nint main(void){return omp_get_max_threads()<1;}")
    if not dene.returncode:
        sp.run([*komut, "-fopenmp", "-o", td / "omp"], check=True)
        kip.append(("OMP", td / "omp", 4))
    else:
        print("OpenMP yok")
    kip += [("K1", kem, 1), ("K4", kem, 4)]
    print("ns", *(ad for ad, _, _ in kip), flush=True)
    for i, (ad, n) in enumerate(ISLER):
        if sec and str(i) not in sec:
            continue
        # Büyük boy aynı sıralama kodunun gerçek işçi açan yoludur.
        islem = 2 if i == 8 else i
        olcum = [olc(exe, islem, n, pay) for _, exe, pay in kip]
        if len({o for o, _ in olcum}) != 1 or int(olcum[0][0].split()[0]) != n:
            raise ValueError((ad, olcum))
        print(ad, *(t[0] for _, t in olcum), *olcum[0][0].decode().split(), flush=True)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(dir="build") as d:
        kiyas(Path(d), sys.argv[1:])
