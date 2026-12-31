"""Kısa kapıda yalnız dil paketi girdileriyle çalış, konuk derleme."""
import hashlib
import io
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from zipfile import BadZipFile, ZipFile

KOK = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(KOK / "tests/surum143"), str(KOK / "tools/surum")]
from duzenleyici import dene, uzanti
from vsix import UZANTI, vsix


VSIX = KOK / "editor/kemgu.vsix"


class Paket(unittest.TestCase):
    def test_ayni(self):
        ilk = vsix()
        self.assertEqual(ilk, vsix())
        self.assertEqual(ilk, VSIX.read_bytes(), "python3 tools/surum/vsix.py editor/kemgu.vsix")
        uzanti(io.BytesIO(ilk))
        with ZipFile(io.BytesIO(ilk)) as z:
            for ad in z.namelist():
                if ad.startswith("extension/"):
                    self.assertEqual(z.read(ad), (UZANTI / ad.removeprefix("extension/")).read_bytes())
        print(f"VSIX {len(ilk)} bayt, SHA-256 {hashlib.sha256(ilk).hexdigest()}")

    def test_bozuk(self):
        veri = vsix()
        with self.assertRaises(BadZipFile):
            uzanti(io.BytesIO(veri[:-22]))
        with self.assertRaisesRegex(ValueError, "CRC"):
            uzanti(io.BytesIO(veri.replace(b"publishDiagnostics", b"publishDiagnosticX", 1)))

    @unittest.skipIf(os.name == 'nt', 'Linux paketinin başlatıcısı')
    def test_komutlar(self):
        with tempfile.TemporaryDirectory(dir=KOK / "build", prefix="İlk ev ") as td:
            ev = Path(td)
            kok = ev / ".local/kemgu"
            for ad in ("bin", "belgeler", "runtime", "editor"):
                (kok / ad).mkdir(parents=True)
            shutil.copy(KOK / "tools/surum/kemgu", kok / "kemgu")
            shutil.copy(KOK / "build/kemgu", kok / "bin/kemgu")
            shutil.copy(KOK / "build/kdl_runtime.o", kok / "runtime")
            shutil.copy(KOK / "belgeler/Duzenleyici.md", kok / "belgeler")
            shutil.copyfile(VSIX, kok / "editor/kemgu.vsix")
            ilk = re.search(rb"^```kemgu\n(.*?)^```$", (KOK / "README.md").read_bytes(), re.M | re.S)
            (ev / "ilk.kem").write_bytes(ilk[1])
            ortam = dict(os.environ, HOME=td, TMPDIR=td)
            dene(kok / "kemgu", ev, ortam)
            if shutil.which("node"):
                # VS Code'un sağladığı modülü yalnız bu geçici uzantı içinde taklit et.
                with ZipFile(kok / "editor/kemgu.vsix") as z:
                    z.extractall(ev)
                arayuz = ev / "extension/node_modules/vscode"
                arayuz.mkdir(parents=True)
                (arayuz / "index.js").write_bytes(b"module.exports = {};")
                subprocess.run(["node", "--test", Path(__file__).resolve().with_name("kurulu.js")],
                               cwd=ev, env=ortam, check=True, timeout=25)


if __name__ == "__main__":
    unittest.main(verbosity=2)
