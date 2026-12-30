"""ASan ile her işleme ayrı süreç. Sızıntı ölçümünü sıfırmış gibi geçirme."""
import os
from pathlib import Path
import sys
import tempfile
import subprocess as sp

from olc import DIZIN, SINIR

sys.path.insert(0, str(DIZIN.parent / "stdlib"))
from ortak import derle


def olc(td):
    for ad, islem in [
        ("tara", "tara(a, 0, top, 4)[0]"),
        ("indirge", "indirge(a, 0, top, 4)"),
        ("sirala", "sirala(a, 4)[0]"),
        ("esle", "esle(a, |x: tam32| x+1, 4)[0]"),
        ("satır", "satir_esle(satirlar(), |s: metin| metin_uzunluk(s), 4)[0]"),
        ("matris", "mat_carp_paralel(a, birler(), 512, 512, 512)[0]"),
    ]:
        kod = """kullan stdlib::paralel::*;
işlev top(x: tam32, y: tam32) -> tam32 { ver x+y; }
işlev satirlar() -> Dizi<metin> {
    değişken satırlar: Dizi<metin> = [];
    iken dizi_boyut(satırlar) < 8193 { dizi_ekle(satırlar, "ç"); }
    ver satırlar;
}
işlev birler() -> Dizi<tam32> {
    değişken a: Dizi<tam32> = dizi_olustur(262144);
    iken dizi_boyut(a) < 262144 { dizi_ekle(a, 1); }
    ver a;
}
işlev main() -> tam32 {
    değişken a = birler();
    yazdir_tam(ISLEM);
    ver 0;
}
""".replace("ISLEM", islem)
        if ad == "sirala":
            kod = kod.replace("262144", "16777216")
        exe = derle(td, kod, True, True)
        komut = [SINIR, exe] if SINIR.is_file() else [exe]
        p = sp.run(komut, timeout=60, capture_output=True,
                   env=dict(os.environ, ASAN_OPTIONS="detect_leaks=1:halt_on_error=1"))
        if p.returncode:
            if p.returncode != 1 or b"ERROR: LeakSanitizer" not in p.stderr:
                raise ValueError((ad, p.returncode, p.stderr))
            print(ad, p.stderr.decode().splitlines()[-1])
            yield ad
        else:
            print(ad, "sızıntı bildirilmedi")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(dir="build") as d:
        if list(olc(Path(d))):
            sys.exit("C216-003 · işçi bölgesi veya kanal belleği kaldı")
