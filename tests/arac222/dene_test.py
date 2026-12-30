"""KEMGU ile keşif, gerçek çağrı ve ilk ayrılan UTF-8 baytı."""
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

ORNEK = '''// işlev dene_yorum() -> tam32 { ver 1; }
sabit S: metin = r#"işlev dene_dize() -> boş { }"#;
modül alt { işlev dene_ic() -> tam32 { ver 7; } }
işlev ondene_hayir() -> tam32 { ver 1; }
işlev dene_ölç() -> mantıksal { ver bekle("ölç", "ölç"); }
işlev dene_son() -> tam32 { ver 0; }
işlev dene_yaz() -> boş { yazdir("çağrıldı"); }'''


def komut(*args):
    return subprocess.run([sys.executable, "-B", "tools/arac222/arac.py", *args],
                          capture_output=True, encoding="utf-8", timeout=60)


class Dene(unittest.TestCase):
    def calistir(self, metin, rc):
        with tempfile.TemporaryDirectory(dir="build") as td:
            dosya = Path(td) / "iki sözcük.kem"
            dosya.write_bytes(metin.encode())
            p = komut("dene", dosya)
            self.assertEqual(p.returncode, rc, p)
            return p.stdout + p.stderr

    def test_kesif(self):
        s = self.calistir(ORNEK, 0)
        self.assertEqual(re.findall(r"GEÇTİ (\w+) [1-9]\d* ns", s), ["dene_ölç", "dene_son", "dene_yaz"])
        self.assertIn("çağrıldı", s)
        self.assertIn("3 sınama, 0 hata", s)

    def test_bozma(self):
        # len("öl".encode()) == 3, "ç".encode()[0] == 195
        s = self.calistir(ORNEK.replace('"ölç");', '"öl");').replace("ver 0;", "ver 256;"), 1)
        self.assertIn("İlk fark, bayt 3 beklenen 195 gelen -1", s)
        self.assertIn("KALDI (1) dene_ölç", s)
        self.assertIn("KALDI (1) dene_son", s)
        self.assertIn("GEÇTİ dene_yaz", s)
        self.assertIn("3 sınama, 2 hata", s)

    def test_ortuk_bos(self):
        s = self.calistir('işlev dene_bos() { yazdir("örtük"); }', 0)
        self.assertIn("örtük", s)
        self.assertIn("GEÇTİ dene_bos", s)

    def test_ret(self):
        for kaynak, ileti in [
            (ORNEK.split("işlev dene_ölç")[0], "bulunamadı"),
            ("işlev dene_a(x: tam32) -> tam32 { ver x; }", "Parametresiz"),
            ("işlev dene_a() -> metin { ver S; }", "Sınama dönüşü"),
        ]:
            with self.subTest(ileti=ileti):
                self.assertIn(ileti, self.calistir(kaynak, 1))


if __name__ == "__main__":
    unittest.main()
