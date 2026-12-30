"""Yerel paket grafiğinde gerçek derleme, sınama ve retler."""
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

from dene_test import komut


class Paket(unittest.TestCase):
    def setUp(self):
        self.kok = Path(self.enterContext(tempfile.TemporaryDirectory(dir="build", prefix="proje 222-")))
        self.a, self.b, self.c = [self.kok / ad for ad in ("örnek", "orta", "alt")]
        for yol in (self.a, self.b, self.c):
            self.basari("yeni", yol)

    def basari(self, *args):
        r = komut(*args)
        self.assertEqual(r.returncode, 0, r)
        return r.stdout

    def ret(self, ileti, *args):
        r = komut(*args)
        self.assertNotEqual(r.returncode, 0, r)
        self.assertIn(ileti, r.stderr)
        self.assertNotIn("Traceback", r.stderr)

    def test_zincir(self):
        self.basari("ekle", self.b, self.c)
        self.basari("ekle", self.a, self.b)
        for ust, alt in ((self.a, self.b), (self.b, self.c)):
            (ust / "kutup.kem").write_bytes(
                f"kullan {alt.name};\ngenel işlev sayi() -> tam32 {{ ver {alt.name}::sayi(); }}".encode())
        self.basari("derle", self.a)
        exe = self.a / "build" / self.a.name
        self.assertEqual(subprocess.check_output([exe]), b"42\n")
        self.assertIn("GEÇTİ dene_sayi", self.basari("dene", self.a))
        # Yaprak her iki yolun da çıktısını değiştirmeli.
        dosya = self.c / "kutup.kem"
        dosya.write_bytes(dosya.read_bytes().replace(b"42", b"43"))
        self.basari("derle", self.a)
        self.assertEqual(subprocess.check_output([exe]), b"43\n")
        r = komut("dene", self.a)
        self.assertEqual(r.returncode, 1)
        self.assertIn("KALDI (1) dene_sayi", r.stdout)
        dosya.write_bytes(b"@")
        self.ret("Kitaplık derlenemedi", "derle", self.a)

    def test_dongu(self):
        self.basari("ekle", self.a, self.b)
        self.basari("ekle", self.b, self.c)
        yol = self.c / "kemgu.json"
        once = yol.read_bytes()
        self.ret("Bağımlılık döngüsü", "ekle", self.c, self.a)
        self.assertEqual(yol.read_bytes(), once)
        veri = json.loads(once)
        veri["yerel"][self.a.name] = "../" + self.a.name
        yol.write_bytes(json.dumps(veri).encode())
        self.ret("Bağımlılık döngüsü", "dene", self.a)

    def test_adlar(self):
        self.ret("Geçersiz paket adı", "yeni", self.kok / "işlev")
        ana = self.kok / "ana"
        self.basari("yeni", ana)
        self.basari("derle", ana)
        self.assertIn("GEÇTİ", self.basari("dene", ana))
        (ana / "kemgu.json").write_bytes('{"ad":"işlev","yerel":{}}'.encode())
        self.ret("Geçersiz paket adı", "derle", ana)

    def test_bozuk(self):
        self.ret("yerel klasör", "ekle", self.a, "https://gecersiz")
        self.basari("ekle", self.a, self.b)
        self.ret("zaten var", "ekle", self.a, self.b)
        dosya = self.b / "kemgu.json"
        for metin, ileti in [
            ("{", "Bozuk paket"),
            ('{"ad":"alt","yerel":{}}', "adı uyuşmuyor"),
            ('{"ad":"orta","yerel":{"alt":"https://gecersiz"}}', "yerel klasör"),
            ('{"ad":"orta","ad":"orta","yerel":{}}', "Yinelenen"),
            ('{"ad":"orta","yerel":{"yok":"../yok"}}', "yok/kemgu.json"),
        ]:
            dosya.write_bytes(metin.encode())
            with self.subTest(ileti=ileti):
                self.ret(ileti, "derle", self.a)


if __name__ == "__main__":
    unittest.main()
