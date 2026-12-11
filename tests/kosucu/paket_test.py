"""Ayrı Git ağacında temiz ve kirli kaynak taşımasını ölçer."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools/kosucu"))
from paket import ac, dogrula, git, sha, yap


class PaketTest(unittest.TestCase):
    def test_temiz_ve_kirli(self):
        with TemporaryDirectory() as td:
            d = Path(td)
            kok = d / "istemci"
            kok.mkdir()
            git(kok, "init", "--quiet")
            (kok / "sil").write_text("sil")
            (kok / "bayt").write_bytes(b"\x00\xffabc")
            (kok / ".gitignore").write_text("build/\n")
            git(kok, "add", ".")
            git(kok, "-c", "user.name=Koşucu", "-c", "user.email=test@loopback.invalid",
                "commit", "--quiet", "-m", "taban")
            p = d / "kaynak.tar"
            temiz = yap(kok, p)
            self.assertFalse(temiz["kirli"])
            ac(p, d / "temiz", sha(p), temiz)
            self.assertEqual(git(d / "temiz", "status", "--porcelain"), b"")
            (kok / "sil").unlink()
            (kok / "bayt").write_bytes(b"\x00\x01\xff")
            (kok / "yeni dosya").write_text("Türkçe", encoding="utf-8")
            (kok / "bağ").symlink_to("yeni dosya")
            (kok / "build").mkdir()
            (kok / "build/gereksiz").touch()
            kirli = yap(kok, p)
            self.assertTrue(kirli["kirli"])
            self.assertEqual(kirli["commit"], temiz["commit"])
            uzak = d / "uzak"
            ac(p, uzak, sha(p), kirli)
            self.assertEqual((uzak / "bayt").read_bytes(), b"\x00\x01\xff")
            self.assertEqual((uzak / "bağ").read_text(encoding="utf-8"), "Türkçe")
            self.assertFalse((uzak / "sil").exists())
            self.assertFalse((uzak / "build").exists())
            with self.assertRaisesRegex(ValueError, "farklı commit"):
                dogrula(uzak, {**kirli, "commit": "f" * 40})
            ozet = sha(p)
            with p.open("ab") as f:
                f.write(b"bozuk")
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                ac(p, d / "bozuk", ozet, kirli)
            self.assertFalse((d / "bozuk").exists())


if __name__ == "__main__":
    unittest.main()
