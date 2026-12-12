"""Depo dışı koşucu ayarını ve tam takım çağrısını sınar."""

from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools/kosucu"))
from hizli import kosucu_ayari, takim_komutu


class HizliTest(unittest.TestCase):
    def test_ayar_dosyasindan_bolunmus_takim(self):
        with TemporaryDirectory() as td:
            yol = Path(td) / "kemgu/kosucu"
            yol.parent.mkdir()
            yol.write_text("# Laboratuvar koşucusu\n\n ssh://kosucu@ornek.invalid:2222 \n", encoding="utf-8")
            ortam = {"XDG_CONFIG_HOME": td}
            komut = takim_komutu("make", 10, ortam)
            self.assertEqual(Path(komut[1]).name, "takim.py")
            self.assertEqual(komut[2:], ["--kosucu=ssh://kosucu@ornek.invalid:2222", "--is", "10"])
            self.assertEqual(kosucu_ayari({**ortam, "KEMGU_HIZLI_KOSUCU": "yerel"}), "yerel")
            yol.write_text("ssh://a@ornek.invalid\nssh://b@ornek.invalid\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "bir adres satırı"):
                kosucu_ayari(ortam)

    def test_ayar_yoksa_yerel_olcum(self):
        with TemporaryDirectory() as td:
            ortam = {"XDG_CONFIG_HOME": td}
            self.assertEqual(takim_komutu("make", 10, ortam),
                             ["make", "--no-print-directory", "-j10", "--output-sync=target", "_test_tumu_olcum"])
            self.assertEqual(takim_komutu("make", 10, {**ortam, "MAKEFLAGS": "k -j1"}),
                             ["make", "--no-print-directory", "_test_tumu_olcum"])

    def test_varsayilan_ev_dizini(self):
        with TemporaryDirectory() as td, patch.object(Path, "home", return_value=Path(td)):
            yol = Path(td) / ".config/kemgu/kosucu"
            yol.parent.mkdir(parents=True)
            yol.write_text("ssh://kosucu@ornek.invalid\n", encoding="utf-8")
            self.assertEqual(kosucu_ayari({}), "ssh://kosucu@ornek.invalid")


if __name__ == "__main__":
    unittest.main()
