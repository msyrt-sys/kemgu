"""Zaman örneğindeki çok satırlı, bütçesiz ve başarısız kapıları ayır."""
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools/yuk"))
from duyarlilik import butceleri_oku, karsilastir


class Sureler(unittest.TestCase):
    def test_esle(self):
        ornek = Path("test/olcum")
        with tempfile.TemporaryDirectory(dir="build") as gecici:
            yuk = Path(gecici) / "zaman.tsv"
            yuk.write_text("calistir_ornek_yavas\t1\t125\t0\ncalistir_ornek_yeni\t1\t11\t0\n"
                           "calistir_ornek_hata\t1\t200\t0\ncalistir_ornek_normal\t1\t200\t2\n",
                           encoding="utf-8")
            sonuc = karsilastir(ornek / "zaman.tsv", yuk, butceleri_oku(ornek / "kapi_butce.tsv"))
            self.assertEqual(sonuc, [("calistir_ornek_yavas", 60, 62, 124, 62, 2),
                                     ("calistir_ornek_yeni", "-", 2, 10, 8, 5)])

    def test_sinifli_takim(self):
        with tempfile.TemporaryDirectory(dir="build") as gecici:
            taban = Path(gecici) / "ilk.tsv"
            yuk = Path(gecici) / "son.tsv"
            taban.write_text("calistir_t\t1\t3\t0\tarm-qemu\n", encoding="utf-8")
            yuk.write_text("calistir_t\t2\t8\t0\tarm-qemu\n", encoding="utf-8")
            self.assertEqual(karsilastir(taban, yuk, {}), [("calistir_t", "-", 2, 6, 4, 3)])
            yuk.write_text("calistir_t\t2\t8\t0\tbilinmeyen\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "bozuk zaman kaydı"):
                karsilastir(taban, yuk, {})
