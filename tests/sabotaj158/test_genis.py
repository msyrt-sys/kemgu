"""Adaylık gözlem gerektirir. Eski süre veya atlama yeterli olmaz."""
import sys
import unittest

sys.path.insert(0, "tools/sabotaj")
from genis import oneri


class Oneri(unittest.TestCase):
    def test_gecis(self):
        temiz = dict(rc=0, saniye=4, tepe_KiB=52000, atlama=0)
        for alan, beklenen in [({}, "aday"), ({"rc": 2}, "geniş"), ({"atlama": 1}, "geniş"),
                               ({"saniye": 11}, "geniş"), ({"tepe_KiB": 300000}, "geniş")]:
            self.assertEqual(oneri("örnek", "MASA", False, temiz | alan)[0], beklenen)
        self.assertEqual(oneri("örnek", "MASA", False, {})[0], "geniş")
        self.assertEqual(oneri("örnek", "ÖNKOŞUL", True, temiz)[0], "ortak")

    def test_kopru_ile_karma_tarif(self):
        temiz = dict(rc=0, saniye=4, tepe_KiB=52000, atlama=0)
        self.assertEqual(oneri("dalga60-ag", "UYGULAMA", False, temiz)[0], "geniş")
        self.assertEqual(oneri("dalga46-i219", "MASA", False, temiz)[0], "aday")
        self.assertEqual(oneri("dalga39-derleyiciler", "TEMEL", False, temiz)[0], "geniş")
