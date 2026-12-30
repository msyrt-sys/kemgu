"""Tekil kapının evreleri birbirini dışlar, hata kodu korunur."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tools/kosucu'))
from evre243 import izle, paylastir


class Evre(unittest.TestCase):
    def test_iki_konuk(self):
        iz = [(2, 'hazırlık', False), (3, 'açılış', True), (4, 'iş', True),
              (5, 'imaj', False), (6, 'açılış', True), (7, 'iş', True),
              (8, 'iş', False)]
        self.assertEqual(paylastir(iz), [7, 9, 11, 8])
        self.assertEqual(paylastir(iz[:-1]), [7, 9, 11, 0])

    def test_konak(self):
        self.assertEqual(paylastir([(5, 'hazırlık', False)]), [0, 0, 5, 0])
        *evreler, sure, konuk, seri, tepe, kod = izle([sys.executable, '-c', 'raise SystemExit(17)'])
        self.assertEqual((konuk, seri, tepe, kod), (0, 0, 0, 17))
        self.assertGreater(sure, 0)
        self.assertAlmostEqual(sum(evreler), sure)
