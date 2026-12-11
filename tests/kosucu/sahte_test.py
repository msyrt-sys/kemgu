"""Sahte taşıma gerçek Git ve make alt süreçlerini ayrı bir kökte çalıştırır."""
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools/kosucu"))
from paket import git
from takim import KOK
from tasima import baglanti


class SahteTest(unittest.TestCase):
    def test_aktarim_ve_make(self):
        with TemporaryDirectory(prefix="k38-") as td:
            kok = Path(td)
            kaynak = kok / "kaynak"
            kaynak.mkdir()
            for d in ("tools/kosucu", "tools/kapi", "test"):
                (kaynak / d).mkdir(parents=True)
            for d, adlar in (
                ("tools/kosucu", ("paket.py", "takim.py", "isci.py", "tasima.py")),
                ("tools/kapi", ("make_tarifleri.py", "siniflar.py")),
                ("test", ("zaman_kabuk.sh", "disk_denetimi.py")),
            ):
                for ad in adlar:
                    shutil.copy2(KOK / d / ad, kaynak / d / ad)
            (kaynak / ".gitignore").write_text("build/\n__pycache__/\n")
            (kaynak / "Makefile").write_text(
                "ifneq ($(ZAMAN_KAYDI),)\n"
                "SHELL := $(abspath test/zaman_kabuk.sh)\n"
                ".SHELLFLAGS = $@ -c\n"
                "export KEMGU_ZAMAN_DOSYASI := $(ZAMAN_KAYDI)\n"
                "endif\n"
                "calistir_x86:\n\t@pwd; test -f 'yeni veri'\n"
                "calistir_diger:\n\t@exit 99\n")
            git(kaynak, "init", "-q")
            git(kaynak, "add", ".")
            git(kaynak, "-c", "user.name=Koşucu", "-c", "user.email=test@loopback.invalid",
                "commit", "-qm", "başlangıç")
            (kaynak / "yeni veri").write_text("yerel fark", encoding="utf-8")
            sonuc = kok / "sonuc"
            sonuc.mkdir()
            hedef = kok / "s"
            with patch("tasima.KOK", kaynak), baglanti(f"sahte:{hedef}", sonuc) as calistir:
                self.assertEqual(calistir(sonuc / "kosucu", ("calistir_x86",)), 0)
            arsiv = sonuc / "kosucu"
            log = (arsiv / "make.log").read_text(encoding="utf-8")
            self.assertIn(str(hedef) + "/k38.", log)
            self.assertNotIn(str(kaynak), log)
            self.assertIn("calistir_x86", (arsiv / "zaman.ham.tsv").read_text(encoding="utf-8"))
            self.assertIn('"kirli": true', (arsiv / "kaynak.json").read_text(encoding="utf-8"))
            self.assertEqual(list(hedef.iterdir()), [])


if __name__ == "__main__":
    unittest.main()
