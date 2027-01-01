"""Kurulum arşivindeki başlatıcı ve gömülü VSIX ile aynı sözleşmeyi sına."""
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory
from zipfile import ZipFile


def kur(dizin):
    subprocess.run([sys.executable, "-IB", "tools/kurulum/paket.py", "--cikti", dizin], check=True)
    arsiv, = dizin.glob("*.tar.gz")
    with tarfile.open(arsiv) as t:
        t.extractall(dizin, filter="data")
    kok = dizin / arsiv.name.removesuffix(".tar.gz")
    with ZipFile(kok / "editor/kemgu.vsix") as z:
        istemci = dizin / "istemci.js"
        istemci.write_bytes(z.read("extension/istemci.js"))
    giris = kok / "kemgu"
    subprocess.run([sys.executable, "-B", "tests/lsp255/ozellik.py", giris], check=True)
    if shutil.which("node"):
        subprocess.run(["node", "tests/lsp255/editor.js", istemci, giris], check=True, timeout=10)
    else:
        print("ATLANDI (Node.js yok): LSP255 VSIX")
    return giris


if __name__ == "__main__":
    with TemporaryDirectory(dir="build") as td:
        kur(Path(td).resolve())
