"""Sınıf toplamını ve saat farkına dayanıklı bölünmüş raporu sınar."""
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

KOK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KOK / "tools/kosucu"))
from olcum import cpu_ozeti
from rapor import bagimlilik_zinciri
from make_tarifleri import Tarif


class RaporTest(unittest.TestCase):
    def test_cpu_bos_suresi(self):
        with TemporaryDirectory() as td:
            yol = Path(td) / "cpu.procstat"
            yol.write_text(
                "10\ncpu  10 0 0 3 2 0 0 0 8 0\n"
                "15\ncpu  20 0 0 8 7 0 0 0 17 0\n"
                "17\ncpu  24 0 0 10 9 0 0 0 20 0\n",
                encoding="ascii")
            self.assertEqual(cpu_ozeti(yol), (50.0, 3.5, 7.0))

    def test_onkosullar_kritik_yolu_degistirir(self):
        tarifler = {
            "test_tumu": Tarif(("calistir_a", "calistir_b"), 0, ""),
            "calistir_a": Tarif(("build/x",), 1, "a"),
            "calistir_b": Tarif((), 2, "b"),
            "build/x": Tarif((), 3, "derle"),
        }
        sureler = {"calistir_a": 25, "calistir_b": 40, "build/x": 20}
        self.assertEqual(bagimlilik_zinciri(tarifler, sureler), (45, ("build/x", "calistir_a")))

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
