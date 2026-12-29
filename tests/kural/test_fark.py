"""İşlev adı ve yerel sıra, ayrı noktalardaki gerilemeyi gizlemesin."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools/kural"))
from fark import BASLIK, fark


def tablo(ad, *siniflar):
    return BASLIK + "\n" + "".join(
        f"{i}\tP010\t{ad}\t{i}\ttanı\t1\t-\t{s}\n" for i, s in enumerate(siniflar, 1))


class Karsilastir(unittest.TestCase):
    def test_ad(self):
        mesaj = list(fark(tablo("parse_blok", "yakalandı"), tablo("parse_blok_ic", "yakalandı")))
        self.assertEqual(mesaj, ["İşlev adı değişti (1)", "  P010 parse_blok → parse_blok_ic #1 (tanı)"])

    def test_iki_kayip(self):
        mesaj = list(fark(tablo("f", "yakalandı", "yakalandı"), tablo("f", "izsiz", "gizli")))
        self.assertEqual(mesaj, ["Koruma kaybı (2)", "  P010 f #1 (tanı, 1) yakalandı → izsiz",
                                 "  P010 f #2 (tanı, 2) yakalandı → gizli"])

    def test_ad_ve_kayip(self):
        mesaj = list(fark(tablo("f", "yakalandı"), tablo("f_ic", "gizli")))
        self.assertIn("  P010 f_ic #1 (tanı, 1) yakalandı → gizli", mesaj)
        self.assertIn("İşlev adı değişti (1)", mesaj)


if __name__ == "__main__":
    unittest.main()
