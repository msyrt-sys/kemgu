"""Dar YAML taslağı ve örneklerin kaynak bağları."""
import subprocess
import unittest

from lexer_test import KEMGU, KOK

DIZIN = KOK / "tools/linguist"
ORNEKLER = DIZIN / "samples/KEMGU"


class LinguistTest(unittest.TestCase):
    def test_tanim(self):
        s = (DIZIN / "languages.yml").read_text(encoding="utf-8")
        self.assertRegex(s, r'\AKEMGU:\n  type: programming\n  color: "#[0-9A-F]{6}"\n'
                            r'  extensions:\n    - "\.kem"\n  tm_scope: source\.kemgu\n'
                            r'  ace_mode: text\n\Z')

    def test_ornekler(self):
        kaynaklar = ["runtime/mimari/x86_64/kem_pci_adres.kem", "drivers/ekran/girdi.kem",
                     "selfhost/lexer.kem", "test/cg_korpus/cg_generic_cesit.kem"]
        self.assertCountEqual((p.name for p in ORNEKLER.glob("*.kem")),
                              (s.split("/")[-1] for s in kaynaklar))
        for yol in kaynaklar:
            p = KOK / yol
            ornek = ORNEKLER / p.name
            s = ornek.read_text(encoding="utf-8")
            self.assertGreater(len(s), 100)
            self.assertLess(len(s), 3000)
            if p.name == "lexer.kem":
                self.assertIn(s, p.read_text(encoding="utf-8"))
            else:
                self.assertEqual(s, p.read_text(encoding="utf-8"))
            subprocess.run([KEMGU, "--check", ornek], capture_output=True, check=True)
