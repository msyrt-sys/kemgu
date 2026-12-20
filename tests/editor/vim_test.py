import sys
import unittest

from lexer_test import KOK

sys.path.insert(0, str(KOK / "tools/editor"))
from vim_uret import SOZ, VIM, vim


class VimTest(unittest.TestCase):
    def test_vim(self):
        metin = VIM.read_text(encoding="utf-8")
        adlar = [ad for s in metin.splitlines() if s.startswith("syntax keyword ")
                 for ad in s.split()[3:]]
        self.assertCountEqual(adlar, set(SOZ["anahtar"]) | set(SOZ["tipler"]))
        self.assertEqual(metin, vim())
        algila = VIM.parents[1] / "ftdetect" / VIM.name
        self.assertIn("*.kem setfiletype kemgu", algila.read_text(encoding="utf-8"))
