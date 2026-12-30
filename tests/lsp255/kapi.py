"""Linux kısa kapısı. Toplu depo eşliği ayrı, burada iki modüllü tanık var."""
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from bicim_eslik import kisa
from duzenle import kos
from olc import olc
from ek_olc import olc as cok_basvuru
from paket import kur


def ana():
    subprocess.run([sys.executable, "-B", "tests/lsp255/artimli.py"], check=True)
    kisa()
    with TemporaryDirectory(dir="build", prefix="lsp255-") as td:
        giris = kur(Path(td).resolve())
        komut = [giris, "--lsp"]
        for n in (100, 1000, 40000):
            olc(komut, n, 1)
        cok_basvuru(komut)
        kos(komut)
    print("LSP255 OK")


if __name__ == "__main__":
    ana()
