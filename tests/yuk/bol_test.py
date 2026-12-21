"""Ayrı Git nesnelerinde gerçek make ve bisect ile ilk aralıklı hatayı bul."""
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools/yuk"))
from bol import git, ikiye_bol, karar
from tekrar import tekrar


def gecmis(d):
    git(d, "init", "--quiet", "--template=")
    kimlikler = []
    with patch.dict(os.environ, {f"GIT_{rol}_{alan}": deger
                                 for rol in ("AUTHOR", "COMMITTER")
                                 for alan, deger in (("NAME", "Deney"), ("EMAIL", "test@localhost"))}):
        for i in range(7):
            komut = "true" if i < 4 else "if test -e iz; then echo ORNEK; exit 1; else touch iz; fi"
            (d / "Makefile").write_text(f"# {i}\n.PHONY: dene\ndene:\n\t@{komut}\n", encoding="utf-8")
            git(d, "add", "Makefile")
            ata = ["-p", kimlikler[-1]] if kimlikler else []
            kimlikler.append(git(d, "commit-tree", git(d, "write-tree"), *ata, "-m", str(i)))
    git(d, "update-ref", "--no-deref", "HEAD", kimlikler[-1])
    return kimlikler


class Bolme(unittest.TestCase):
    def test_kararsiz(self):
        with tempfile.TemporaryDirectory(dir="build") as td:
            log = Path(td) / "kosum.log"
            for rc, atlama, metin in [(124, False, ""), (0, True, "ATLANDI"),
                                      (2, False, "make: *** No rule to make target")]:
                log.write_text(metin, encoding="utf-8")
                tur = dict(log=str(log), rc=rc, atlama=atlama)
                with self.assertRaisesRegex(ValueError, "Karar verilemedi"):
                    karar(dict(turlar=[tur], istenen=1), None)

    def test_aday(self):
        with tempfile.TemporaryDirectory(dir="build") as td:
            d = Path(td)
            depo = d / "deney"
            depo.mkdir()
            s = gecmis(depo)
            (depo / "Makefile").write_text("yerel değişiklik", encoding="utf-8")
            once = git(depo, "status", "--porcelain")

            def olc(kopya):
                return tekrar("dene", 2, "yok", cwd=kopya, kok=d / "yuk")

            def ara(ilk, son, imza="ORNEK"):
                return ikiye_bol(ilk, son, olc, imza=imza, depo=depo, kok=d / "yuk")

            self.assertEqual(ara(s[0], s[6]), s[4])
            self.assertEqual(ara(s[3], s[4]), s[4])
            with self.assertRaisesRegex(ValueError, "Kötü uçta"):
                ara(s[0], s[2])
            with self.assertRaisesRegex(ValueError, "Başka hata"):
                ara(s[0], s[6], "YOK")
            self.assertEqual(git(depo, "rev-parse", "HEAD"), s[-1])
            self.assertEqual(git(depo, "status", "--porcelain"), once)
            self.assertEqual((depo / "Makefile").read_text(encoding="utf-8"), "yerel değişiklik")
            self.assertFalse((depo / ".git/BISECT_START").exists())
