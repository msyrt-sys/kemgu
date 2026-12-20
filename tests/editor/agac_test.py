import json
import re
import unittest

from lexer_test import KOK

AGAC = KOK / "tools/editor/tree-sitter-kemgu"


class AgacTest(unittest.TestCase):
    def test_dugumler(self):
        js = (AGAC / "grammar.js").read_text(encoding="utf-8")
        kurallar = set(re.findall(r"^    (\w+): [$_] =>", js, re.M))
        self.assertTrue({"kaynak", "islev", "yapi", "esles", "cagri", "ikili"} <= kurallar)
        self.assertFalse(set(re.findall(r"\$\.(\w+)", js)) - kurallar)
        dugumler = json.loads((AGAC / "dugumler.json").read_text(encoding="utf-8"))
        self.assertEqual(set(dugumler), {k for k in kurallar if not k.startswith("_")})
        for ad, alanlar in dugumler.items():
            # Devam satırları da bir sonraki kuralın başlangıcına kadar dahildir.
            kural = re.split(r"^    \w+: ", js.split(f"    {ad}: ", 1)[1], 1, re.M)[0]
            self.assertEqual(alanlar, re.findall(r"field\('(\w+)'", kural), ad)
