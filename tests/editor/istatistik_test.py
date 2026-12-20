import sys
import unittest

from lexer_test import KOK

sys.path.insert(0, str(KOK / "tools/editor"))
from dil_istatistik import agac, dil, say


class IstatistikTest(unittest.TestCase):
    def test_say(self):
        self.assertEqual(say([("ö.kem", 2), ("x.kem", 4), ("y.c", 2), ("doc/z.c", 80)]),
                         [{"dil": "KEMGU", "dosya": 2, "bayt": 6, "yuzde": 75.0},
                          {"dil": "C", "dosya": 1, "bayt": 2, "yuzde": 25.0}])
        for yol in ["README.md", "a/vendor/b.kem", "build/a.py", "generated/x.kem",
                    "drivers/ortak/harf_veri.kem", "tools/linguist/samples/KEMGU/girdi.kem"]:
            self.assertIsNone(dil(yol), yol)
        with self.assertRaises(ValueError):
            say([("docs/x.py", 1)])

    def test_git(self):
        yollar = dict(agac("HEAD"))
        self.assertGreater(yollar["selfhost/codegen.kem"], 0)
        self.assertIn("KEMGU", [s["dil"] for s in say(yollar.items())])
