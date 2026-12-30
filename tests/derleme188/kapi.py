"""Kısa kapı. Gerçek KEMGU, clang, llvm-split ve bağlayıcı kullanılır."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import redirect_stderr
from io import StringIO
from pathlib import Path
import resource
import shutil
import signal
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, "tools/derleme")
import anotasyon
import esdeger
from olcum188 import X86, hazirla, kaynak_ir, tek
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

    def test_ince(self):
        def bagla():
            with TemporaryDirectory(dir=self.d) as tmp:
                d = Path(tmp)
                r = derle(d, self.ir, self.cc, self.bag, 4, 2, thin=True, depo=self.depo)
                return r["lld_yeni"], (d / "program").read_bytes()

        n, ilk = bagla()
        self.assertGreater(n, 0)
        self.assertEqual(bagla(), (0, ilk))
        for p in (self.kok / "lld").glob("*.nesne"):
            p.write_bytes(p.read_bytes()[:-2])
        with redirect_stderr(StringIO()) as hata:
            self.assertEqual(bagla(), (n, ilk))
        self.assertEqual(hata.getvalue().count("bozuk kayıt"), n)

    def test_govde(self):
        for thin in (False, True):
            self.kur(thin=thin)
        veri = self.src.read_bytes()
        self.assertEqual(veri.count(b"x+11;"), 1)
        self.src.write_bytes(veri.replace(b"x+11;", b"x+99;"))
        self.ir = kaynak_ir(self.d, self.src, self.ek)
        for thin in (False, True):
            with self.subTest(thin=thin):
                n, _ = self.kur(thin=thin, beklenen=sum(range(32)) - 11 + 99)
                self.assertEqual(n, 1)

    def test_ciplak(self):
        # C188-003. Çekirdek yalnız malloc ve memset sunar. LLVM ikisini
        # calloc ile değiştirirse gerçek x86 bağlayıcısı bunu reddetmeli.
        self.ir.write_bytes(b"""target triple = "x86_64-unknown-none-elf"
declare ptr @malloc(i64)
declare void @llvm.memset.p0.i64(ptr, i8, i64, i1)
define ptr @ayir(i64 %n) noredzone {
  %p = call ptr @malloc(i64 %n)
  call void @llvm.memset.p0.i64(ptr %p, i8 0, i64 %n, i1 false)
  ret ptr %p
}
""")
        bag = ["-e", "ayir", "--defsym=malloc=0x1000", "--defsym=memset=0x2000"]
        for thin in (False, True):
            with self.subTest(thin=thin), TemporaryDirectory(dir=self.d) as tmp:
                d = Path(tmp)
                derle(d, self.ir, X86, bag, 2, 2, thin=thin)
                self.assertEqual(subprocess.check_output(["nm", "-u", d / "program"]), b"")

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

    def test_ortak(self):
        # Aynı IR için iki ayrı kapı, iki bağlama ve iki çalıştırma.
        beklenen = (0, f"{sum(range(32))}\n".encode())
        with patch.object(anotasyon, "Onbellek", return_value=self.depo), \
                patch.object(subprocess, "run", wraps=subprocess.run) as kos:
            for kapi in (anotasyon, esdeger):
                self.assertEqual(kapi.kos("build/kemgu", self.src, self.d / kapi.__name__), beklenen)
            komutlar = [c.args[0] for c in kos.call_args_list]
            self.assertEqual(sum("-c" in k for k in komutlar), 1)
            self.assertEqual(sum("build/kdl_runtime.o" in k for k in komutlar), 2)
            self.assertEqual(sum("--llvm" in k for k in komutlar), 2)

    def test_gelistir(self):
        # Paket sarmalayıcısını özel bir kurulum ağacında da çalıştır.
        for ad, dosya in [("bin", "kemgu"), ("runtime", "kdl_runtime.o")]:
            (self.d / ad).mkdir()
            (self.d / ad / dosya).symlink_to(Path("build", dosya).resolve())
        arac = self.d / "kemgu"
        shutil.copy2("tools/surum/kemgu", arac)
        x = self.d / "deneme"
        subprocess.run([arac, "--gelistir", "derle", self.src, "-o", x], check=True)
        self.assertEqual(subprocess.check_output([x]), f"{sum(range(32))}\n".encode())
        self.assertEqual(subprocess.check_output([arac, "--gelistir", "calistir", self.src]),
                         f"{sum(range(32))}\n".encode())
        dizi = self.d / "dizi.kem"
        dizi.write_text("işlev main() -> tam32 { değişken d: Dizi<tam32> = [1,2]; ver dizi_al(d,5); }",
                        encoding="utf-8", newline="")
        for kaynak, tani in [
            ("test/bolme/sifir_bolen.kem", "sifira bolme"),
            ("test/kaydirma/sag_degisken.kem", "kaydirma miktari gecersiz"),
            ("test/vektor/degisken_disi.kem", "vektor lane indeksi gecersiz"),
            ("test/vektor/yukle_bos.kem", "vektor dizi siniri asildi"),
            (dizi, "PANIK"),
        ]:
            with self.subTest(kaynak=kaynak):
                for komut in ([arac, "--gelistir", "derle"],
                              [sys.executable, "-B", "tools/derleme/derle188.py",
                               "--temiz", "--kip", "gelistir"]):
                    x.unlink(missing_ok=True)
                    subprocess.run([*komut, kaynak, "-o", x], stdout=subprocess.PIPE, check=True)
                    r = subprocess.run([x], capture_output=True, timeout=5)
                    self.assertEqual(r.returncode, -signal.SIGABRT)
                    self.assertIn(tani.encode(), r.stderr)

    def test_gecersiz(self):
        self.ir.write_bytes(b"define i32 @bozuk() {")
        with self.assertRaisesRegex(RuntimeError, "error:"):
            self.kur(adet=1)
        self.assertFalse(list(self.kok.glob("*.nesne")))


if __name__ == "__main__":
    # panik182.sh: Linux borusunda 0 da döküm yardımcısını başlatır.
    _, ust = resource.getrlimit(resource.RLIMIT_CORE)
    resource.setrlimit(resource.RLIMIT_CORE, (1 if ust else 0, ust))
    # Kapı, dışarıdaki eski kayıtları okumadan kendi özel deposunu sınar.
    with patch.dict("os.environ", KEMGU_IR_ONBELLEK="1", KEMGU_CEKIRDEK_ONBELLEK="1",
                    KEMGU_ELF_ONBELLEK="1"):
        unittest.main(verbosity=2)
