import json
import sys
import unittest

from lexer_test import KOK

sys.path.insert(0, str(KOK / "tools/editor"))
from gramer_uret import GRAMER, SOZ, gramer, siniflar


class UretimTest(unittest.TestCase):
    def test_gramer(self):
        self.assertEqual(json.loads(GRAMER.read_text(encoding="utf-8")), gramer())

    def test_fazla(self):
        with self.assertRaises(ValueError):
            siniflar({**SOZ, "anahtar": {**SOZ["anahtar"], "uydurma": "YENI"}})
