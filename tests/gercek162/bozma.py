"""Geçici kopyada gerçek kapının dört farklı nedenle reddettiğini göster."""

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def degistir(yol, eski, yeni):
    metin = yol.read_text(encoding="utf-8")
    if metin.count(eski) != 1:
        raise ValueError(f"Tekil bozma noktası bulunamadı: {eski}")
    yol.write_text(metin.replace(eski, yeni), encoding="utf-8", newline="")


def dene(tur, ileti):
    with tempfile.TemporaryDirectory(dir="build", prefix="boz162-") as klasor:
        kok = Path(klasor)
        (kok / "build").mkdir()
        for arac in ("kemgu", "kdl_runtime.o"):
            shutil.copy2(Path("build") / arac, kok / "build" / arac)
        kaynak = kok / "ornekler/gercek"
        shutil.copytree("ornekler/gercek", kaynak)
        test = kok / "tests/gercek162"
        shutil.copytree("tests/gercek162", test)
        if tur == "beklenen":
            degistir(test / "ornekler.tsv", "\t3 -3 2\n", "\t3 -3 7\n")
        elif tur == "eksik":
            (kaynak / "oyun.kem").unlink()
        elif tur == "sıfır":
            for yol in kaynak.glob("*.kem"):
                yol.unlink()
        elif tur == "süre":
            degistir(kaynak / "defter_model.kem", "i = i + 1;", "i = i + 0;")
        else:
            raise ValueError(tur)
        sonuc = subprocess.run([sys.executable, "-B", "tests/gercek162/kapi.py"],
                               cwd=kok, capture_output=True, encoding="utf-8", timeout=30)
        if sonuc.returncode != 1 or not sonuc.stderr.startswith(ileti):
            raise RuntimeError(f"{tur}: rc={sonuc.returncode} {sonuc.stdout} {sonuc.stderr}")
        print(f"{tur} reddedildi · {sonuc.stderr.strip()}", flush=True)


if __name__ == "__main__":
    dene("beklenen", "çıktı uyuşmazlığı: defter-O0")
    dene("eksik", "eksik program veya fazladan kayıt: 39/40 {'oyun'}")
    dene("sıfır", "sıfır program")
    dene("süre", "zaman aşımı:")
