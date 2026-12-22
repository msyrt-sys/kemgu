"""H5 PXE sözleşmesini gerçek aygıt olmadan doğrula."""
from tempfile import TemporaryDirectory
import unittest

from dayanim_test import KOK, kos, sol

ORTAK = ('KABUK_HAZIR', 'AHCI port 0 bos', 'NVME YOL MSI-X CQ1 66',
         'RAMDISK bagli /mnt/agram yazilabilir')
G6 = ('KABUK UYARI klavye yok; seri konsol girdisi', 'HDA_ADIM 7 bagli 1',
      'PCI_BAR 251 0 adres yüksek eşlendi UC', 'PCI_BAG 251 bağlı')


def seri(satirlar):
    return ''.join(s+'\r\n' for s in satirlar).encode()


class Kapi(unittest.TestCase):
    def dene(self, veri, rc, *args):
        with TemporaryDirectory(dir=KOK/'build') as tmp:
            yol = KOK/tmp/'seri'
            yol.write_bytes(veri)
            r = kos('kapi_denetle.py', yol, *args)
        self.assertEqual(r.returncode, rc, r)
        return r.stdout

    def test_kapsam(self):
        self.assertIn('atlanan=0 eksik=0', self.dene(sol(seri(ORTAK+G6)), 0))
        self.assertIn('atlanan=4 eksik=0', self.dene(seri(ORTAK), 0, '--qemu'))
        self.assertIn('eksik=4', self.dene(seri(ORTAK), 1))

    def test_eksik(self):
        for s in ORTAK+G6:
            veri = seri(t for t in ORTAK+G6 if s != t)
            self.assertIn('eksik=1', self.dene(veri, 1))
        self.assertIn('eksik=1', self.dene(seri(ORTAK)[:-1], 1, '--qemu'))

    def test_yasak(self):
        for s in ('HATA', 'PANIK:', 'ISTISNA', 'İSTİSNA', 'EFI HATA'):
            ozet = self.dene(seri(ORTAK+(s,)), 1)
            self.assertIn('eksik=4', ozet)
            self.assertIn('yasak=1', ozet)
            self.assertIn(s, ozet)
            self.assertIn('yasak=1', self.dene(seri(ORTAK+(s,)), 1, '--qemu'))

    def test_fark(self):
        with TemporaryDirectory(dir=KOK/'build') as tmp:
            eski, yeni = KOK/tmp/'eski', KOK/tmp/'yeni'
            eski.write_bytes(sol(seri(G6+ORTAK+('önce', 'önce'))))
            yeni.write_bytes(seri(ORTAK+G6+('sonra', 'sonra')))
            r = kos('kapi_denetle.py', yeni, '--onceki', eski)
            self.assertEqual(r.returncode, 0, r)
            self.assertEqual(r.stdout.splitlines()[:4],
                             ['yeni=1', "yeni 'sonra'", 'kaybolan=1', "kaybolan 'önce'"])
            yeni.write_bytes(seri(ORTAK+G6+('PANIK: deneme',)))
            r = kos('kapi_denetle.py', yeni, '--onceki', yeni)
            self.assertEqual(r.returncode, 1, r)
            self.assertIn('yeni=0\nkaybolan=0\n', r.stdout)
            self.assertIn('yasak=1', r.stdout)

    def test_bozuk(self):
        self.assertIn('eksik=8', self.dene(b'', 1))
        self.dene(b'{"yon":"al"}\n', 2)


if __name__ == '__main__':
    unittest.main()
