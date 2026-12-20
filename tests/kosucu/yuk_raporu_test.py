"""Kilit ve süre kayıtları, bozuk veri ve iki yıl sınırı."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

KOK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KOK / "tools/kapi"))
from yuk_raporu import farklar, kilitler, oku


class Yuk(unittest.TestCase):
    def test_kilit(self):
        with TemporaryDirectory() as td:
            yol = Path(td) / "gunluk"
            yol.write_text("31.12 23:59:58 bekliyor pid=1 bir dizin\n"
                           "01.01 00:00:00 bekliyor pid=2 b\n"
                           "01.01 00:00:02 aldı     pid=1 bir dizin\n", encoding="utf-8")
            (d, bas, son), = kilitler(yol, 2026)
            self.assertEqual((d, son - bas), (Path("bir dizin"), 4))
            yol.write_text("bozuk", encoding="utf-8")
            with self.assertRaises(ValueError):
                list(kilitler(yol, 2026))

    def test_sure(self):
        o, _ = oku(KOK / "test/olcum/zaman.tsv")
        taban = {"calistir_ornek_yavas": 60, "calistir_ornek_hata": 5}
        self.assertEqual(list(farklar(taban, [o])), [(2, "calistir_ornek_yavas", 60, 1)])
        with TemporaryDirectory() as td:
            yol = Path(td) / "zaman.tsv"
            yol.write_text("calistir_a\t1\t2\t0\tx86-qemu\n", encoding="utf-8")
            self.assertEqual(oku(yol)[1], {"calistir_a": "x86-qemu"})
            yol.write_text("calistir_a\t3\t2\t0\tx86-qemu\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                oku(yol)


if __name__ == "__main__":
    unittest.main()
