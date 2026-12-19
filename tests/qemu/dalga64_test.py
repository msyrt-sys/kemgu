"""Dalga 64 konak ölçümleri için bağımsız örnekler."""
from pathlib import Path
import sys
import unittest

KOK = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(KOK / "tools/kosucu"), str(KOK / "tools/kapi")]
import profil


class Profil(unittest.TestCase):
    def test_sinif(self):
        for ad, tur in (("qemu-system-x86", "qemu"), ("qemu-system-aar", "qemu"),
                        ("python3.12", "python"), ("ld.lld", "llvm"), ("clang-18", "llvm"),
                        ("mkfs.fat", "imaj"), ("mcopy", "imaj"), ("sleep", "sleep"),
                        ("codegen", "kemgu"), ("bash", "diger")):
            self.assertEqual(profil.sinif(ad), tur)

    @unittest.skipUnless(sys.platform.startswith("linux"), "Linux /proc gerekir")
    def test_surec_agaci(self):
        kod = "import subprocess; subprocess.run(['sleep','.15']); sum(range(5000000)); exit(17)"
        sonuc = profil.izle([sys.executable, "-c", kod], .005)
        self.assertEqual(sonuc["rc"], 17)
        self.assertGreater(sonuc["duvar"]["sleep"], 0)
        self.assertGreater(sonuc["cpu"]["python"], 0)
        self.assertGreaterEqual(sonuc["sure"], .15)
        self.assertEqual(profil.izle(["true"])["rc"], 0)


if __name__ == "__main__":
    unittest.main()
