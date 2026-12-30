"""İsabeti ve tek tek geçersizleştirme nedenlerini gerçek çıktı üzerinde ölç."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, "tools/arac222")
import bagla
from bicim import KEMGU


class Baglama(unittest.TestCase):
    def test_tazelik(self):
        d = Path(self.enterContext(tempfile.TemporaryDirectory(dir="build")))
        ir, hedef, kayit = d / "ana.ll", d / "ana", d / "kayit"
        def kaynak(i):
            veri = f"işlev main() -> tam32 {{ ver {i}; }}".encode()
            ir.write_bytes(subprocess.check_output([KEMGU, "--llvm"], input=veri))

        def kos(rc, adet):
            hedef.unlink(missing_ok=True)
            with patch.object(subprocess, "run", wraps=subprocess.run) as cagir:
                bagla.bagla(ir, hedef, kayit)
                self.assertEqual(cagir.call_count, adet)
            self.assertEqual(subprocess.run([hedef]).returncode, rc)

        kaynak(42)
        kos(42, 1)
        kos(42, 0)
        kaynak(43)
        kos(43, 1)
        kayit.write_bytes(kayit.read_bytes()[:-1])
        kos(43, 1)
        with patch.object(bagla, "BAYRAKLAR", ["-O1", "-fuse-ld=lld"]):
            kos(43, 1)
            kos(43, 0)
            once = bagla.anahtar(ir)
            with patch.object(bagla, "RUNTIME", ir):
                self.assertNotEqual(once, bagla.anahtar(ir))


if __name__ == "__main__":
    unittest.main()
