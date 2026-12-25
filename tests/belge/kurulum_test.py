"""Kurulum tarifindeki bozuk veya tehlikeli örnekler sürece ulaşmamalı."""
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools/kapi"))
import kurulum
import sanal


class KurulumTest(unittest.TestCase):
    def degistir(self, yol, eski, yeni):
        metin = yol.read_text(encoding="utf-8")
        self.assertIn(eski, metin)
        gecici = TemporaryDirectory(dir="build")
        self.addCleanup(gecici.cleanup)
        belge = Path(gecici.name) / yol.name
        belge.write_text(metin.replace(eski, yeni, 1), encoding="utf-8")
        return belge

    def test_konak(self):
        kurulum.oku(kurulum.GIRIS)
        for eski, yeni in (("gcc binutils", "gcc"), ("file llvm", "file"),
                           ("compiler-rt", "compiler"), ("--llvm", "--yanlis"),
                           ("ortak sunucu", "ortak paket")):
            with self.subTest(eski=eski):
                dosya = self.degistir(kurulum.GIRIS, eski, yeni)
                with patch.object(kurulum, "GIRIS", dosya), self.assertRaises(ValueError):
                    kurulum.oku(dosya)

    def test_imaj_dizini(self):
        depo = Path.cwd()
        hedef = str(depo / "build/kurulum-abc_12")
        fsck = f"{hedef}/gecici/esp.fat: 14 files"
        self.assertEqual(sanal.imaj_dizini(depo, f"{hedef}\n{fsck}\n"), hedef)
        for kayit in (fsck, f"{hedef}\n{hedef}2", "/dev/yok"):
            with self.assertRaises(ValueError):
                sanal.imaj_dizini(depo, kayit)

    def test_ic_make(self):
        yollar = ["tests/qemu/sarmal/aarch64", "tests/qemu/sarmal/x86_64", "bin"]
        with patch.dict(os.environ, PATH=os.pathsep.join(yollar), MAKEFLAGS="-j2"):
            ortam = sanal.klon_ortami()
        self.assertEqual(ortam["PATH"], "bin")
        self.assertNotIn("MAKEFLAGS", ortam)

    def test_sanal(self):
        for ad in ("x86", "arm"):
            sanal.komut(sanal.tarif(), ad, Path("build"))
        for eski, yeni in (("snapshot=on", "snapshot=off"), ("$D/gpt.img", "/dev/yok"),
                           ("-nic none", "-nic user"), ("sanal arm", "sanal x86"),
                           ("make kurulum_imajlari", "sudo apt-get install x")):
            with self.subTest(eski=eski):
                dosya = self.degistir(sanal.KILAVUZ, eski, yeni)
                with self.assertRaises(ValueError):
                    sanal.komut(sanal.tarif(dosya), "arm", Path("build"))


if __name__ == "__main__":
    unittest.main()
