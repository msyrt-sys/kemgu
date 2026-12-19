"""Dalga 64 konak ölçümleri için bağımsız örnekler."""
from pathlib import Path
import sys
import unittest

KOK = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(KOK / "tools/kosucu"), str(KOK / "tools/kapi")]
import profil


class Profil(unittest.TestCase):
    def test_sinif(self):
        for ad, tur in (("qemu-system-x86", "qemu"), ("qemu-system-aar", "qemu"),
                        ("python3.12", "python"), ("ld.lld", "llvm"), ("clang-18", "llvm"),
                        ("mkfs.fat", "imaj"), ("mcopy", "imaj"), ("sleep", "sleep"),
                        ("codegen", "kemgu"), ("bash", "diger")):
            self.assertEqual(profil.sinif(ad), tur)

    @unittest.skipUnless(sys.platform.startswith("linux"), "Linux /proc gerekir")
    def test_surec_agaci(self):
        kod = "import subprocess; subprocess.run(['sleep','.15']); sum(range(5000000)); exit(17)"
        sonuc = profil.izle([sys.executable, "-c", kod], .005)
        self.assertEqual(sonuc["rc"], 17)
        self.assertGreater(sonuc["duvar"]["sleep"], 0)
        self.assertGreater(sonuc["cpu"]["python"], 0)
        self.assertGreaterEqual(sonuc["sure"], .15)
        self.assertEqual(profil.izle(["true"])["rc"], 0)


class Tarama(unittest.TestCase):
    def test_onkosul(self):
        from make_tarifleri import Tarif
        from uzun_once import tarama_sirasi
        t = Tarif((), 1, "true")
        ilk = "calistir_ilk"
        d = {ilk: t, "grup": Tarif((ilk, "calistir_ikinci"), 0, ""),
             "calistir_ikinci": t, "calistir_son": t}
        s = tarama_sirasi(d, [ilk, "grup", "calistir_son"], 2)
        self.assertIn("calistir_son: | _kemgu_tarama_2", s)
        self.assertNotIn(ilk, s)
        self.assertNotIn("grup", s)

    def test_kirmizi_korunur(self):
        from tempfile import TemporaryDirectory
        from make_tarifleri import Tarif
        from uzun_once import tarama_sirasi
        import subprocess
        t = {f"calistir_{i}": Tarif((), 1, "true") for i in range(8)}
        with TemporaryDirectory(dir=KOK/"build") as w:
            p = Path(w)/"deney.mk"
            p.write_text(" ".join(t) + ":\n\t@echo $@\n\t@test $@ != calistir_1\n"
                         + tarama_sirasi(t, t, 2), encoding="utf-8")
            r = subprocess.run(["make", "--no-print-directory", "-f", str(p), "-j2", "-k", *t],
                               cwd=w, capture_output=True, text=True)
            self.assertEqual(r.returncode, 2)
            self.assertCountEqual(r.stdout.split(), t.keys())


if __name__ == "__main__":
    unittest.main()
