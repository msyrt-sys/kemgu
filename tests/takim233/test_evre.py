"""Ölçümde bir aralık iki sütuna eklenmez, hatalı kapı başarılı sayılamaz."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tools/kosucu'))
from evre233 import evre, olc, sirala


class Evre(unittest.TestCase):
    def test_sira(self):
        liste = sirala()
        self.assertEqual(len(dict(liste)), 30)
        self.assertEqual(liste, sorted(liste, key=lambda x: -x[1]))
        self.assertIn('surum143_prova', dict(liste))

    def test_cakisma(self):
        self.assertEqual(evre({'llvm', 'qemu'}, True, False), 'derleme')
        self.assertEqual(evre({'qemu'}, True, False), 'açılış')
        self.assertEqual(evre({'qemu'}, False, False), 'bekleme')
        self.assertEqual(evre({'sleep'}, False, True), 'bekleme')
        self.assertEqual(evre({'qemu'}, False, True), 'denetim')

    def test_cikis(self):
        rc, sure, *konuk = olc([sys.executable, '-c', 'raise SystemExit(17)'])
        self.assertEqual(rc, 17)
        self.assertEqual(konuk, [0, 0, 0])
        self.assertGreater(sure[-1], 0)
        self.assertAlmostEqual(sum(sure[:-1]), sure[-1])
