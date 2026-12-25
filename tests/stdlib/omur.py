"""Aynı hesap, iki boy ve iki kip. Tepe bölge kapasitesi ve tahliye sayısı."""

from pathlib import Path
import os
import subprocess as sp
import tempfile
from ortak import asan_ekle, kutuphane, oku, kos


def olc(td, tah):
    ir, kem, e = [td / ("omur." + uz) for uz in ("ll", "kem", "exe")]
    kem.write_text(kutuphane("metin") + "\n" + oku("tests/stdlib/omur.kem"), encoding="utf-8")
    with ir.open("wb") as cikti:
        sp.run(
            ["build/kemgu", "--llvm", "--tahliye" if tah else "--tahliye-yok", kem],
            check=True,
            timeout=30,
            stdout=cikti,
        )
    asan_ekle(ir)
    sp.run(
        [
            "clang",
            "-Iruntime",
            "-std=c11",
            ir,
            "tests/stdlib/omur.c",
            "-lpthread",
            "-fsanitize=address",
            "-o",
            e,
        ],
        check=True,
        timeout=30,
    )
    for n in (25000, 100000):
        sonuc, tepe, say = map(int, kos(e.resolve(), n).split())
        print(f"tahliye={tah}, n={n}, sonuç={sonuc}, tepe={tepe}, tahliye sayısı={say}")
        if sonuc != sum(len(str(i)) for i in range(n)) + n - 1 or (say > 0) != tah:
            raise ValueError("Sonuç veya tahliye sayısı")
        yield tepe


if __name__ == "__main__":
    os.environ["KEMGU_TAHLIYE_ESIK"] = "65536"
    with tempfile.TemporaryDirectory(dir="build") as yol:
        a, b = olc(Path(yol), False)
        c, d = olc(Path(yol), True)
        if not (0 < 2 * a < b and 0 < d <= c * 1.5 and d < b / 2):
            raise SystemExit("Tepe kapasitesi denetimi başarısız")
