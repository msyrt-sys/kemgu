"""Bellek sınırını bağımsız süreçler, sahte konuklar ve süreç ölümüyle sınar."""
import os
from pathlib import Path
from subprocess import PIPE, Popen, TimeoutExpired
import sys
from tempfile import TemporaryDirectory
from time import monotonic, sleep
import unittest

ARACLAR = Path(__file__).resolve().parents[2] / "tools/kosucu"
sys.path.insert(0, str(ARACLAR))
from kabul import havuz_kur, pay_al
import subprocess


ISCI = """
import sys
from pathlib import Path
from kabul import pay_al

yol, mib, ad = sys.argv[1:]
yol = Path(yol)
(yol / (ad + ".istek")).touch()
with pay_al(yol, int(mib)):
    (yol / (ad + ".kabul")).touch()
    sys.stdin.readline()
"""


class KabulTest(unittest.TestCase):
    def setUp(self):
        td = TemporaryDirectory()
        self.addCleanup(td.cleanup)
        self.havuz = havuz_kur(Path(td.name) / "havuz", 12)

    def isci(self, mib, ad):
        env = {**os.environ, "PYTHONPATH": str(ARACLAR)}
        p = Popen([sys.executable, "-c", ISCI, str(self.havuz), str(mib), ad], stdin=PIPE, stderr=PIPE, env=env)
        self.addCleanup(self.durdur, p)
        self.bekle(ad + ".istek", p)
        return p

    @staticmethod
    def durdur(p):
        try:
            p.communicate(timeout=.1)
        except TimeoutExpired:
            p.kill()
            p.communicate(timeout=4)

    def bekle(self, ad, surec):
        bas = monotonic()
        while not (self.havuz / ad).exists():
            self.assertIsNone(surec.poll())
            self.assertLess(monotonic() - bas, 5, f"işçi kaydı gelmedi: {ad}")
            sleep(.01)

    def test_tavani_asmadan_ortusur(self):
        ilk = self.isci(8, "ilk")
        self.bekle("ilk.kabul", ilk)
        buyuk = self.isci(6, "buyuk")
        kucuk = self.isci(4, "kucuk")
        self.bekle("kucuk.kabul", kucuk)
        self.assertFalse((self.havuz / "buyuk.kabul").exists(), "8 + 6 MiB aynı anda kabul edildi")
        self.assertEqual(ilk.communicate(input=b"\n", timeout=4)[1], b"")
        self.assertEqual(ilk.returncode, 0)
        self.bekle("buyuk.kabul", buyuk)

    def test_surec_olunce_pay_geri_gelir(self):
        ilk = self.isci(12, "ilk")
        self.bekle("ilk.kabul", ilk)
        ilk.kill()
        ilk.wait(timeout=4)
        ikinci = self.isci(12, "ikinci")
        self.bekle("ikinci.kabul", ikinci)

    def test_sigmayacak_kapi_hemen_duser(self):
        with self.assertRaisesRegex(ValueError, "13 MiB gerektiriyor"):
            with pay_al(self.havuz, 13):
                self.fail("kapasite dışı kapı başladı")

    def test_qemusuz_konakta_kapi_pay_almadan_kosar(self):
        """CI'da QEMU yok: kabul sarmalayıcısı kapıyı reddetmemeli, kapı kendini atlar."""
        betik = (f"import sys; sys.path.insert(0, {str(ARACLAR)!r}); import kabul;"
                 "kabul.qemu_var = lambda bul=None: {qemu};"
                 "kabul.tablo_oku = lambda: {{'calistir_dev': 13}};"
                 "sys.argv = ['kabul', {havuz!r}, 'calistir_dev', 'sh', '-c', 'exit 7'];"
                 "sys.exit(kabul.main())")
        for qemu, beklenen in ((False, 7), (True, 1)):
            r = subprocess.run([sys.executable, "-c", betik.format(qemu=qemu, havuz=str(self.havuz))],
                               capture_output=True, text=True, check=False)
            self.assertEqual(r.returncode, beklenen, (qemu, r.stderr))
        self.assertIn("13 MiB gerektiriyor", r.stderr)


if __name__ == "__main__":
    unittest.main()
