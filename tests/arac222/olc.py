"""Kısa araç akışlarını aynı girdide ve aynı işlemci çekirdeğinde karşılaştır."""
import json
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

        # Geçişli bağımlılık maliyeti için on gerçek modül.
        for i in range(10):
            modul = Path(td) / f"a{i}"
            modul.mkdir()
            baglar = {f"a{i-1}": f"../a{i-1}"} if i else {}
            bildirim = {"ad": modul.name, "yerel": baglar}
            (modul / "kemgu.json").write_bytes(json.dumps(bildirim).encode())
            govde = (f"kullan a{i-1}; genel işlev sayi() -> tam32 {{ ver a{i-1}::sayi(); }}"
                     if i else "genel işlev sayi() -> tam32 { ver 42; }")
            (modul / "kutup.kem").write_bytes(govde.encode())
        (modul / "ana.kem").write_bytes(
            "kullan a9; işlev main() -> tam32 { yazdir_tam(a9::sayi()); ver 0; }".encode())
        olc("derle zincir", [arac, "derle", modul], b"Derlendi")
        if subprocess.check_output([modul / "build/a9"]) != b"42\n":
            raise ValueError("Zincir çıktısı yanlış")
