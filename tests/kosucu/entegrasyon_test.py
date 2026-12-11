"""Entegrasyon betiğinin doğru make hedefini ve seçenekleri verdiğini sınar."""
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest

KOK = Path(__file__).resolve().parents[2]


class EntegrasyonTest(unittest.TestCase):
    def test_secici(self):
        with TemporaryDirectory() as td:
            kok = Path(td)
            make = kok / "make"
            make.write_text('#!/bin/sh\nprintf "%s\\n" "$@"\n')
            make.chmod(0o755)
            env = {**os.environ, "PATH": str(kok) + os.pathsep + os.environ["PATH"],
                   "KEMGU_TEST_IS": "7"}
            env.pop("KOSUCU", None)
            for kosucu in (None, "", "sahte:/tmp/k38-s"):
                with self.subTest(kosucu=kosucu):
                    ayar = env if kosucu is None else {**env, "KOSUCU": kosucu}
                    r = subprocess.run([str(KOK / "otomasyon/test_takimi.sh")], cwd=kok, env=ayar,
                                       capture_output=True, text=True, check=True)
                    secenek = ["-k", "-j7", "--output-sync=target"]
                    hedef = (["test_tumu_olcum"] if kosucu is None
                             else ["test_tumu_bolunmus", "KOSUCU=" + (kosucu or "yerel"),
                                   "KOSUCU_YEREL_IS=7"])
                    self.assertEqual(r.stdout.splitlines(), secenek + hedef)


if __name__ == "__main__":
    unittest.main()
