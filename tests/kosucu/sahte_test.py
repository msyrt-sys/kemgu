"""Sahte taşıma gerçek Git ve make alt süreçlerini ayrı bir kökte çalıştırır."""
from pathlib import Path
import contextlib
import json
import os
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools/kosucu"))
from paket import git
from takim import KOK
from tasima import Sahte, ayrik_kos, baglanti, sureli


class SahteTest(unittest.TestCase):
    @contextlib.contextmanager
    def agac(self):
        with TemporaryDirectory(prefix="k38-") as td:
            kok = Path(td)
            kaynak = kok / "kaynak"
            kaynak.mkdir()
            for d in ("tools/kosucu", "tools/kapi", "test"):
                (kaynak / d).mkdir(parents=True)
            for d, adlar in (
                ("tools/kosucu", ("paket.py", "takim.py", "isci.py", "tasima.py", "bellek.py", "bellek.tsv", "olcum.py", "kabul.py", "kaynak.py", "sureler.py")),
                ("tools/kapi", ("atlama.py", "make_tarifleri.py", "siniflar.py", "kilitli.py")),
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
                "test_tumu: calistir_x86 calistir_diger calistir_yavas\n"
                "calistir_x86:\n\t@pwd; test -f 'yeni veri'\n"
                "calistir_diger:\n\t@exit 99\n"
                "calistir_yavas:\n\t@sleep 10\n")
            git(kaynak, "init", "-q")
            git(kaynak, "add", ".")
            git(kaynak, "-c", "user.name=Koşucu", "-c", "user.email=test@loopback.invalid",
                "commit", "-qm", "başlangıç")
            (kaynak / "yeni veri").write_text("yerel fark", encoding="utf-8")
            sonuc = kok / "sonuc"
            sonuc.mkdir()
            with patch("tasima.KOK", kaynak):
                yield kaynak, sonuc, kok / "s"

    def test_aktarim_ve_make(self):
        with self.agac() as (kaynak, sonuc, hedef):
            with baglanti(f"sahte:{hedef}", sonuc) as calistir:
                self.assertEqual(calistir(sonuc / "kosucu", ("calistir_x86",)), 0)
            arsiv = sonuc / "kosucu"
            log = (arsiv / "make.log").read_text(encoding="utf-8")
            self.assertIn(str(hedef) + "/k38.", log)
            self.assertNotIn(str(kaynak), log)
            self.assertIn("calistir_x86", (arsiv / "zaman.ham.tsv").read_text(encoding="utf-8"))
            self.assertIn('"kirli": true', (arsiv / "kaynak.json").read_text(encoding="utf-8"))
            self.assertEqual(list(hedef.iterdir()), [])

    def test_make_kirmizi(self):
        with self.agac() as (_, sonuc, hedef), baglanti(f"sahte:{hedef}", sonuc) as calistir:
            self.assertEqual(calistir(sonuc / "kosucu", ("calistir_diger",)), 2)
            self.assertIn("Error 99", (sonuc / "kosucu/make.log").read_text(encoding="utf-8"))

    def test_tcg_yalniz_kosucu_komutuna_eklenir(self):
        gercek_kos = Sahte.kos
        komutlar = []

        def kaydet(self, args, **ayar):
            if args[0] == "timeout":
                komutlar.append(args)
            return gercek_kos(self, args, **ayar)

        with (self.agac() as (_, sonuc, hedef), patch.object(Sahte, "kos", kaydet),
              patch.dict(os.environ, {"KOSUCU_X86_TCG": "1", "KEMGU_HIZLANDIRICI": "auto"}),
              baglanti(f"sahte:{hedef}", sonuc) as calistir):
            self.assertEqual(calistir(sonuc / "kosucu", ("calistir_x86",)), 0)
            self.assertEqual(os.environ["KEMGU_HIZLANDIRICI"], "auto")
        self.assertEqual(len(komutlar), 1)
        self.assertIn("--tcg", komutlar[0])

    def test_hata_yollari(self):
        gercek_kos = Sahte.kos

        def ekle(kip):
            def kos(self, ham, **ayar):
                args = list(ham)
                if args[:2] == ["python3", "-c"]:
                    if kip == "bozuk":
                        with Path(args[3]).open("ab") as f:
                            f.write(b"sabotaj")
                    if kip == "commit":
                        bilgi = json.loads(args[-1])
                        args[-1] = json.dumps({**bilgi, "commit": "0" * 40})
                if args[0] == "timeout":
                    if kip == "kopma":
                        return subprocess.CompletedProcess(args, 255, b"", b"baglanti koptu")
                    if kip == "olum":
                        return sureli([sys.executable, "-c", "import os, signal; os.kill(os.getpid(), signal.SIGKILL)"],
                                      timeout=3, capture_output=True)
                return gercek_kos(self, args, **ayar)
            return kos

        for kip, tani in (("bozuk", "SHA-256"), ("commit", "farklı commit"),
                          ("kopma", "bağlantısı koptu"), ("olum", "süreci sonlandı"),
                          ("sure", "zaman aşımı")):
            with (self.subTest(kip=kip), self.agac() as (_, sonuc, hedef),
                  patch.object(Sahte, "kos", ekle(kip)), patch("tasima.TAKIM_SURESI", 0.25)):
                with baglanti(f"sahte:{hedef}", sonuc) as calistir:
                    with self.assertRaisesRegex(RuntimeError, tani):
                        calistir(sonuc / "kosucu", ("calistir_yavas",))
                self.assertEqual(list(hedef.iterdir()), [])

    def test_konagi_yerelle_paylasir(self):
        with TemporaryDirectory() as td, patch("tasima.konak", return_value=(20, 65536)):
            self.assertEqual(Sahte(td, 5).en_cok, 10)
            self.assertEqual(Sahte(td, 16).en_cok, 4)
            self.assertEqual(Sahte(td, 6, 2).en_cok, 7)

    def test_ulasamayan_ssh_yerel(self):
        r = subprocess.CompletedProcess([], 255, b"", b"adres erisilemiyor")
        with TemporaryDirectory() as td, patch("tasima.SSH.kos", return_value=r) as kos:
            with baglanti("ssh://kullanici@ornek.invalid", Path(td)) as calistir:
                self.assertIsNone(calistir)
            self.assertIn("adres erisilemiyor", (Path(td) / "baglanti.log").read_text())
        kos.assert_called_once_with(["true"], capture_output=True, timeout=8)

    def test_ayrik_isci_ssh_kopunca_tek_sonuc_yazar(self):
        with TemporaryDirectory(prefix="k40-ayrik-") as td:
            yuva = Path(td)
            betik = yuva / "depo/tools/kosucu/ayrik.py"
            betik.parent.mkdir(parents=True)
            shutil.copy2(KOK / "tools/kosucu/ayrik.py", betik)
            dosya = yuva / "sayac"
            komut = ["sh", "-c", 'echo tur >> "$1"; sleep 0.15', "sh", dosya]
            olaylar = []
            tasima = Sahte(yuva)
            gercek = tasima.kos
            kopmalar = {"baslat", "durum"}

            def kopan_ssh(args, **ayar):
                sonuc = gercek(args, **ayar)
                for ad in tuple(kopmalar):
                    if ad in args:
                        kopmalar.remove(ad)
                        return subprocess.CompletedProcess(args, 255, b"", b"SSH koptu")
                return sonuc

            with patch.object(tasima, "kos", kopan_ssh), patch("tasima.SORGU_ARALIGI", 0.01):
                self.assertEqual(ayrik_kos(tasima, yuva, komut, olaylar.append).returncode, 0)
            self.assertEqual(dosya.read_text(), "tur\n")
            self.assertEqual(len(olaylar), 4)


if __name__ == "__main__":
    unittest.main()
