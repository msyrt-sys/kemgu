from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

KOK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KOK / "tools/kapi"))
from takim182 import en_uzun, oku


class Dokum(unittest.TestCase):
    def oku(self, metin):
        with TemporaryDirectory() as td:
            yol = Path(td) / "zaman.tsv"
            yol.write_text(metin, encoding="utf-8", newline="")
            return oku(yol)

    def test_tarif(self):
        kayit = self.oku("/tmp/a\n-rw-r--r-- b\na\t1\t2\t0\nb\t1\t4\t1\na\t5\t7\t0\tdiger\n")
        self.assertEqual(len(kayit), 3)
        self.assertEqual([(k.ad, k.sure, k.kod) for k in en_uzun(kayit)],
                         [("b", 3, 1), ("a", 2, 0)])
        self.assertEqual(en_uzun(kayit, 1), [kayit[1]])

    def test_bozuk(self):
        for veri in ("", "k\t1\t0\t0", "k\t0\tnan\t0", "k\t0\t1\t-1", "k\t0\t1", "k\t0\t1\t0\n/bozuk"):
            with self.subTest(veri=veri), self.assertRaises(ValueError):
                self.oku(veri)
