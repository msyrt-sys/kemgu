"""Kısa araç akışlarını aynı girdide ve aynı işlemci çekirdeğinde karşılaştır."""
from pathlib import Path
import subprocess
import sys
import tempfile
from time import perf_counter_ns


def olc(ad, args, beklenen):
    sure = []
    for _ in range(5):
        bas = perf_counter_ns()
        p = subprocess.run([sys.executable, "-B", *args], capture_output=True, check=True, timeout=30)
        sure.append((perf_counter_ns() - bas) / 1e6)
        if beklenen not in p.stdout:
            raise ValueError(p)
    print(ad, "ilk / en az ms", round(sure[0], 3), round(min(sure[1:]), 3))


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(dir="build") as td:
        kok = Path(td) / "ornek"
        arac = "tools/arac222/arac.py"
        subprocess.run([sys.executable, "-B", arac, "yeni", kok], check=True)
        tek = Path(td) / "tek.kem"
        tek.write_bytes('işlev dene_tek() -> mantıksal { ver bekle("bir", "bir"); }'.encode())
        olc("dene proje", [arac, "dene", kok], "1 sınama, 0 hata".encode())
        olc("dene dosya", [arac, "dene", tek], b"dene_tek")
        olc("derle proje", [arac, "derle", kok], b"Derlendi")
        olc("biçim", ["tools/arac222/bicim.py", tek], b"dene_tek")
        if subprocess.check_output([kok / "build/ornek"]) != b"42\n":
            raise ValueError("Program çıktısı yanlış")
