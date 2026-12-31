"""Yankı, komut sonu ve bir sonraki olayı gerçek Unix soketinde ayır."""
from concurrent.futures import ThreadPoolExecutor
from io import StringIO
import socket
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from bekle import BeklemeAsimi
from seri257 import YankiliHat


class Seri(unittest.TestCase):
    def setUp(self):
        import yuk.uzun107  # Seri koşucunun yerel modül yollarını kurar.
        from yuk.seri108 import Hat
        from masaustu_oyna import Soket

        bag, self.uc = socket.socketpair()
        self.addCleanup(bag.close)
        self.addCleanup(self.uc.close)
        self.uc.settimeout(2)
        hat = Hat('', StringIO())
        hat.seri = Soket(bag, hat.gunluk)
        with patch('bekle._saat', return_value=lambda: 0):
            self.s = YankiliHat(hat, SimpleNamespace(poll=lambda: None), lambda _: [])

    def test_parcali(self):
        hazir = b'KABUK_HAZIR\n'
        olay = b'MASA ISLENDI\n'
        eski = b'EKRAN OZET ilk\n' + hazir
        self.s.seri.bekleyen.extend(eski)

        def konuk():
            onek = b'\r\x1b[2K> '
            for harf in 'aaş':
                kod = harf.encode()
                self.assertEqual(self.uc.recv(len(kod), socket.MSG_WAITALL), kod)
                onek += kod
                self.uc.sendall(onek[:-1])
                self.uc.sendall(onek[-1:])
            self.assertEqual(self.uc.recv(1), b'\r')
            self.uc.sendall(b'\nyeni\n'+hazir+olay)

        with ThreadPoolExecutor(1) as havuz:
            sonuc = havuz.submit(konuk)
            v = self.s.komut('aaş', sure=2)
            sonuc.result()
        self.assertTrue(v.startswith(eski))
        self.assertTrue(v.endswith('> aaş\nyeni\n'.encode()+hazir))
        self.assertEqual(self.s.bekle(olay, sure=1), olay)

    def test_kayip(self):
        # Yalnız son harf ve önceki komutun istemi, tam yankı sayılmaz.
        self.uc.sendall(b'a\nKABUK_HAZIR\n')
        with self.assertRaises(BeklemeAsimi):
            self.s.komut('ab', sure=.05)
        self.assertEqual(self.uc.recv(128), b'a')

    def test_eski_yanki(self):
        self.s.seri.bekleyen.extend(b'\r\x1b[2K> a\nKABUK_HAZIR\n')
        with self.assertRaisesRegex(AssertionError, 'önce'):
            self.s.komut('a', sure=.05)

    def eski_soket(self, n):
        veri = b'\r\x1b[2K> a\nKABUK_HAZIR\n'
        self.s.seri.bekleyen.extend(veri[:n])
        self.uc.sendall(veri[n:])
        with self.assertRaisesRegex(AssertionError, 'önce'):
            self.s.komut('a', sure=.2)
        self.uc.setblocking(False)
        with self.assertRaises(BlockingIOError):
            self.uc.recv(1)
        self.assertEqual(self.s.bekle(sure=.2), veri)

    def test_soket(self):
        self.eski_soket(0)

    def test_bolunen(self):
        self.eski_soket(3)

    def test_satir(self):
        for metin in ('', 'x\ry', 'x\ny'):
            with self.assertRaises(ValueError):
                self.s.komut(metin, sure=.05)
