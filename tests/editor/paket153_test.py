"""Dağıtılacak VS Code uzantısının bildirimleri ve üretilen grameri."""
import json
import sys
import unittest
from pathlib import Path

KOK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KOK / "editor"))
from gramer import HEDEF, uret

UZANTI = HEDEF.parents[1]


def oku(ad):
    return json.loads((UZANTI / ad).read_text(encoding="utf-8"))


class Paket(unittest.TestCase):
    def test_gramer(self):
        gramer, = oku("package.json")["contributes"]["grammars"]
        self.assertEqual((UZANTI / gramer["path"]).resolve(), HEDEF)
        self.assertEqual(oku(gramer["path"]), uret())

    def test_dil(self):
        paket = oku("package.json")
        self.assertTrue((UZANTI / paket["main"]).is_file())
        self.assertFalse(paket["capabilities"]["untrustedWorkspaces"]["supported"])
        katki = paket["contributes"]
        self.assertEqual(katki["configuration"]["properties"]["kemgu.serverPath"]["scope"], "machine")
        self.assertCountEqual([k["command"] for k in katki["commands"]], ["kemgu.denetle", "kemgu.calistir"])
        dil, = katki["languages"]
        self.assertEqual((dil["id"], dil["extensions"]), ("kemgu", [".kem"]))
        ayar = oku(dil["configuration"])
        self.assertEqual(ayar["comments"], dict(lineComment="//", blockComment=["/*", "*/"]))
        self.assertEqual(ayar["brackets"], [list(c) for c in ("{}", "[]", "()")])
        for ac, kapat in ayar["brackets"]:
            self.assertIn([ac, kapat], ayar["autoClosingPairs"])
            self.assertRegex("   " + kapat, ayar["indentationRules"]["decreaseIndentPattern"])
            self.assertRegex("işlev ölç() " + ac + " // gövde", ayar["indentationRules"]["increaseIndentPattern"])
        for satir in ("// {", "a < b", 'ver "{";', "/* ( */"):
            self.assertNotRegex(satir, ayar["indentationRules"]["increaseIndentPattern"])
