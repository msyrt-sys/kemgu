"""Kurulu VSIX ile üç gezinme isteğinin her birini beş kez ölç."""
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, "tests/lsp255")
from paket import kur

with TemporaryDirectory(dir="build") as td:
    d = Path(td).resolve()
    giris = kur(d)
    subprocess.run(["node", "tests/lsp275/ek.js", d/"istemci.js", giris,
                    sys.argv[1] if sys.argv[1:] else "500"], check=True, timeout=90)
