"""Sınıf toplamını ve saat farkına dayanıklı bölünmüş raporu sınar."""
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

KOK = Path(__file__).resolve().parents[2]


class RaporTest(unittest.TestCase):
    def test_sinif_kritik_yol_ve_verim(self):
        with TemporaryDirectory() as td:
            yol = Path(td) / "zaman.tsv"
            yol.write_text("calistir_x86\t1000\t1006\t0\tx86-qemu\n"
                           "calistir_arm\t6000\t6004\t0\tarm-qemu\n")
            r = subprocess.run([sys.executable, str(KOK / "tools/kosucu/rapor.py"),
                                str(yol), td, "--kip", "bölünmüş", "--duvar", "8", "--is", "2"],
                               env={**os.environ, "ZAMAN_BUTCE_SIKI": "0"},
                               capture_output=True, encoding="utf-8", check=True)
            for ifade in ("Takım kipi: bölünmüş", "duvar saati 00 dk 08 sn",
                          "x86-qemu 00 dk 06 sn", "arm-qemu 00 dk 04 sn",
                          "Kritik yol (en uzun kapı): calistir_x86", "Paralellik verimi: %62.5"):
                self.assertIn(ifade, r.stdout)


if __name__ == "__main__":
    unittest.main()
