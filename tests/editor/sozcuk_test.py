import json
import sys
import unittest

from lexer_test import KOK

sys.path.insert(0, str(KOK / "tools/editor"))
from sozcuk_uret import SOZLUK, uret


class SozcukTest(unittest.TestCase):
    def test_tablo(self):
        self.assertEqual(json.loads(SOZLUK.read_text(encoding="utf-8")), uret())
