import json
import sys
import unittest

from lexer_test import KOK

sys.path.insert(0, str(KOK / "tools/editor"))
from sozcuk_uret import SOZLUK, tablo, uret


class SozcukTest(unittest.TestCase):
    def test_tablo(self):
        self.assertEqual(json.loads(SOZLUK.read_text(encoding="utf-8")), uret())

    def test_bayt(self):
        with self.assertRaises(ValueError):
            tablo(r'x[] = {{"i\xc5\x9f", 2, TOK_IS},};', "x")
