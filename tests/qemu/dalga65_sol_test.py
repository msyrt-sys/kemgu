"""Fiziksel aygıt açmadan SOL satırlarını ve zaman sınırını dene."""
import os
from pathlib import Path
import select
import sys
from concurrent.futures import ThreadPoolExecutor
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'tools/g6'))
from sol_komut import komut_yolla
from calisma_dizini import calisma_dizini


class SolKomut(unittest.TestCase):
    def setUp(self):
        w = Path(self.enterContext(calisma_dizini(prefix='fifo65-', soket=False)))
        self.fifo = w/'fifo'
        os.mkfifo(self.fifo)
        self.kayit = w/'sol.log'
        self.kayit.write_bytes(b'KABUK_HAZIR\n')

    def yolla(self, komut='ses rapor', satir='KABUK_HAZIR', sure=.1):
        return komut_yolla(self.fifo, self.kayit, komut, satir, sure)

    def oku(self):
        fd = os.open(self.fifo, os.O_RDONLY | os.O_NONBLOCK)
        self.addCleanup(os.close, fd)
        return fd

    def test_yeni_tam_satir(self):
        fd = self.oku()
        with ThreadPoolExecutor(1) as isler:
            islem = isler.submit(self.yolla, 'echo ölçüm', 'ölçüm', 3)
            self.assertTrue(select.select([fd], [], [], 2)[0])
            self.assertEqual(os.read(fd, 128), 'echo ölçüm\r'.encode())
            with self.kayit.open('ab', buffering=0) as f:
                f.write('ön ölçüm\n'.encode())
                f.write('ölçüm'.encode()[:1])
                f.write('ölçüm'.encode()[1:] + b'\r\n')
            self.assertEqual(islem.result(), 'ölçüm')

    def test_bayat_satir(self):
        self.oku()
        with self.assertRaisesRegex(TimeoutError, 'Günlük'):
            self.yolla()

    def test_okuyucu_yok(self):
        with self.assertRaisesRegex(TimeoutError, 'okuyucusu'):
            self.yolla()

    def test_yanlis_yol(self):
        with self.assertRaises(ValueError):
            komut_yolla(self.kayit, self.kayit, 'echo', 'tamam', .1)
        self.assertEqual(self.kayit.read_bytes(), b'KABUK_HAZIR\n')

    def test_cok_satir(self):
        with self.assertRaises(ValueError):
            self.yolla('echo x\rses dene')

    def test_buyuk_komut(self):
        fd = self.oku()
        with self.assertRaises(ValueError):
            self.yolla('x'*os.fpathconf(fd, 'PC_PIPE_BUF'))


if __name__ == '__main__':
    unittest.main()
