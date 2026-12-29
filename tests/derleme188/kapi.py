"""Kısa kapı. Gerçek KEMGU, clang, llvm-split ve bağlayıcı kullanılır."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import redirect_stderr
from io import StringIO
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, "tools/derleme")
from olcum188 import hazirla, kaynak_ir, tek
from onbellek188 import Onbellek, anahtar
from parca188 import derle


class Kapi(unittest.TestCase):
    def setUp(self):
        gecici = TemporaryDirectory(dir="build", prefix="sinama188-")
        self.addCleanup(gecici.cleanup)
        self.d = Path(gecici.name)
        self.kok = self.d / "depo"
        self.depo = Onbellek(self.kok)
        self.src, self.ek, self.cc, self.bag = hazirla(self.d, "yuz")
        self.ir = kaynak_ir(self.d, self.src, self.ek)

    def kur(self, *, thin=False, adet=4, beklenen=sum(range(32)), depo=True):
        with TemporaryDirectory(dir=self.d) as tmp:
            d = Path(tmp)
            r = derle(d, self.ir, self.cc, self.bag, adet, 2, thin, depo=self.depo if depo else None)
            x = d / "program"
            self.assertEqual(subprocess.check_output([x]), f"{beklenen}\n".encode())
            return r["derlenen"], x.read_bytes()

    def test_cikti(self):
        self.assertEqual(len(self.src.read_bytes().splitlines()), 100)
        tek(self.d, self.ir, self.cc, self.bag)
        self.assertEqual(subprocess.check_output([self.d / "program"]), f"{sum(range(32))}\n".encode())
        for thin in (False, True):
            with self.subTest(thin=thin):
                n, ilk = self.kur(thin=thin, depo=False)
                self.assertEqual(n, 4)
                self.assertEqual(self.kur(thin=thin), (4, ilk))
                self.assertEqual(self.kur(thin=thin), (0, ilk))

    def test_govde(self):
        self.kur()
        veri = self.src.read_bytes()
        self.assertEqual(veri.count(b"x+11;"), 1)
        self.src.write_bytes(veri.replace(b"x+11;", b"x+99;"))
        self.ir = kaynak_ir(self.d, self.src, self.ek)
        n, _ = self.kur(beklenen=sum(range(32)) - 11 + 99)
        self.assertEqual(n, 1)

    def test_bozuk(self):
        _, ilk = self.kur()
        a, b, c, _ = self.kok.glob("*.nesne")
        a.write_bytes(b"")
        b.write_bytes(b.read_bytes()[:-1])
        c.write_bytes(next(y for y in self.kok.glob("*.nesne") if y not in (a, b, c)).read_bytes())
        with redirect_stderr(StringIO()) as hata:
            self.assertEqual(self.kur(), (3, ilk))
        self.assertEqual(hata.getvalue().count("bozuk kayıt"), 3)
        self.assertEqual(self.kur(), (0, ilk))

    def test_anahtar(self):
        kim = self.depo.arac
        k = anahtar(b"ir", ["a", "bc"], kim)
        self.assertNotEqual(k, anahtar(b"ir", ["ab", "c"], kim))
        self.assertNotEqual(k, anahtar(b"ir", ["a", "bc"], (*kim[:2], "başka sürüm", kim[3])))
        self.assertNotEqual(k, anahtar(b"ir", ["a", "bc"], (*kim[:3], "başka hedef")))
        self.kur()
        self.cc = ["-O0"]
        self.assertEqual(self.kur()[0], 4)

    def test_temiz(self):
        self.kur()
        with patch.dict("os.environ", KEMGU_IR_ONBELLEK="0"):
            self.assertEqual(self.kur()[0], 4)

    def test_butce(self):
        self.depo.adet = 2
        self.kur()
        self.assertEqual(len(list(self.kok.glob("*.nesne"))), 2)
        self.depo = Onbellek(self.d / "dar", sinir=1)
        self.kur()
        self.assertFalse(list(self.depo.kok.glob("*.nesne")))

    def test_yaris(self):
        with ThreadPoolExecutor(max_workers=2) as havuz:
            a, b = havuz.map(lambda _: self.kur(), range(2))
        self.assertEqual(a[0] + b[0], 4)
        self.assertEqual(a[1], b[1])

    def test_gecersiz(self):
        self.ir.write_bytes(b"define i32 @bozuk() {")
        with self.assertRaisesRegex(RuntimeError, "error:"):
            self.kur(adet=1)
        self.assertFalse(list(self.kok.glob("*.nesne")))


if __name__ == "__main__":
    # Kapı, dışarıdaki eski kayıtları okumadan kendi özel deposunu sınar.
    with patch.dict("os.environ", KEMGU_IR_ONBELLEK="1", KEMGU_CEKIRDEK_ONBELLEK="1",
                    KEMGU_ELF_ONBELLEK="1"):
        unittest.main(verbosity=2)
