"""Dalga 237'de eşiği geçmeyen satırların taban ikililerini incele."""
from pathlib import Path
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lig215"))
from olcum import GRUP, kur, lig

TABAN = "4c318fac4170a314278b8a656fe1b8d6076a7a87"


def incele():
    lig.sinirla()
    lig.TABAN = TABAN
    for grup in ("dizi", "metin", "dosya"):
        with tempfile.TemporaryDirectory(prefix="makine246-", dir="build") as yol:
            ikili = kur(Path(yol), grup, GRUP[grup].split())
            # Eski kol tabandan gelir. C karşılıkları clig_ ile başlar.
            print(grup, flush=True)
            subprocess.run(["objdump", "-d", ikili], check=True)


if __name__ == "__main__":
    incele()
