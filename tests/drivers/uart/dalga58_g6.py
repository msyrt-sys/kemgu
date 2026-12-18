"""G6 için yalnız yerel soketler ve geçici test verileri."""
from pathlib import Path
import sys
import tempfile
import unittest
import xml.etree.ElementTree as xml

sys.path.insert(0, 'tools/g6')
import guc
import m900_amt_test as ws


class Yerel(unittest.TestCase):
    def setUp(self):
        yer = tempfile.TemporaryDirectory(dir='build')
        self.addCleanup(yer.cleanup)
        self.w = Path(yer.name)
        self.dosya = self.w/'sahte'
        self.dosya.write_bytes(b'ornek-satir\r\n')
        self.dosya.chmod(0o600)


class Guc(Yerel):
    def test_izin(self):
        self.assertEqual(guc.parola_oku(self.dosya), 'ornek-satir')
        bag = self.w/'bag'
        bag.symlink_to(self.dosya.name)
        with self.assertRaises(OSError):
            guc.parola_oku(bag)
        self.dosya.chmod(0o644)
        with self.assertRaises(ValueError):
            guc.parola_oku(self.dosya)

    def test_bicim(self):
        for b in (b'\n', b'iki\nsatir', b'a\0b', b'x'*1025):
            self.dosya.write_bytes(b)
            with self.assertRaises(ValueError):
                guc.parola_oku(self.dosya)

    def test_wsman(self):
        # CIM_PowerManagementService.RequestPowerStateChange_OUTPUT, ReturnValue.
        sunucu = ws.AmtTest()
        sunucu.setUp()
        self.addCleanup(sunucu.tearDown)
        s = sunucu.server
        for komut, kod in [('ac', '2'), ('kapat', '8'), ('yeniden-baslat', '10')]:
            guc.uygula(komut, self.dosya, '127.0.0.1', s.server_port)
            yol, kimlik, govde = s.istekler[-1]
            self.assertEqual(yol, '/wsman')
            self.assertIn('username="admin"', kimlik)
            self.assertNotIn('ornek-satir', kimlik)
            self.assertNotIn(b'ornek-satir', govde)
            self.assertEqual(xml.fromstring(govde).findtext('.//{*}PowerState'), kod)
        s.kod = 2
        with self.assertRaises(ValueError):
            guc.uygula('ac', self.dosya, '127.0.0.1', s.server_port)
        self.assertEqual(s.sorgular, 4)


if __name__ == '__main__':
    unittest.main()
