"""Bootstrap IR isabetini ve içerik değişince yeniden üretimi sınar."""

from contextlib import redirect_stdout
from io import StringIO
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

KOK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KOK / "tools/kapi"))
from bootstrap_onbellek import guncelle


class BootstrapOnbellekTest(unittest.TestCase):
    def test_iceri_aktarilan_modulun_icerigi_degisirse_derle(self):
        with TemporaryDirectory() as td, redirect_stdout(StringIO()):
            dizin = Path(td)
            derleyici, kaynak = dizin / "kemgu", dizin / "giris.kem"
            modul, urun = dizin / "bagimlilik.kem", dizin / "stage0.ll"
            derleyici.write_bytes(b"kemgu")
            kaynak.write_text("kullan bagimlilik;\n", encoding="utf-8")
            modul.write_bytes(b"birinci")
            onceki = modul.stat()

            def derle(_komut, *, stdout, check):
                self.assertTrue(check)
                stdout.write(modul.read_bytes())

            with patch("bootstrap_onbellek.subprocess.run", side_effect=derle) as kos:
                guncelle(derleyici, kaynak, urun)
                guncelle(derleyici, kaynak, urun)
                self.assertEqual(kos.call_count, 1)
                self.assertEqual(urun.read_bytes(), b"birinci")

                modul.write_bytes(b"sonraki")
                os.utime(modul, ns=(onceki.st_atime_ns, onceki.st_mtime_ns))
                guncelle(derleyici, kaynak, urun)
                self.assertEqual(kos.call_count, 2)
                self.assertEqual(urun.read_bytes(), b"sonraki")

                urun.write_bytes(b"bozuk")
                guncelle(derleyici, kaynak, urun)
                self.assertEqual(kos.call_count, 3)
                self.assertEqual(urun.read_bytes(), b"sonraki")


if __name__ == "__main__":
    unittest.main()
