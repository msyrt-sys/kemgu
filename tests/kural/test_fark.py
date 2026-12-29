"""İşlev adı ve yerel sıra, ayrı noktalardaki gerilemeyi gizlemesin."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools/kural"))
from fark import BASLIK, fark
from olc import kanit
from denemeler import GEREKCE, denemeler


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


class Izsiz(unittest.TestCase):
    def test_eksik_ve_bayat(self):
        durum = dict.fromkeys(GEREKCE, ())
        n = next(iter(durum))
        durum[n] = ("yakalandı",)
        durum[-1] = ()
        with self.assertRaisesRegex(ValueError, rf"eksik \[-1\], bayat \[{n}\]"):
            kanit({}, durum, [])

    def test_yinelenen_deneme(self):
        with TemporaryDirectory(dir="build") as tmp:
            liste = list(denemeler(Path(tmp)))
            n, ilk = next((n, d) for n, d in liste if n in GEREKCE)
            # Üç farklı dosya adına aynı içeriği yazmak yeterli olmasın.
            for no, d in liste:
                if no == n:
                    d.yol.write_bytes(ilk.yol.read_bytes())
            with self.assertRaisesRegex(ValueError, f"{n} için üç ayrı"):
                kanit({d: () for _, d in liste}, dict.fromkeys(GEREKCE, ()), liste)


if __name__ == "__main__":
    unittest.main()
