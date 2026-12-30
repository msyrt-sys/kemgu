"""Aynı saatle yavaş ilerlemeyi, eski kareyi ve durmuş konuğu ayır."""
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from arm_kabuk_parite import ArmKabuk
from bekle import bekle, BeklemeAsimi, konak_bekle, konuk_izle
from dalga42_masaustu_kahin import uygulama_hucre
from piksel139 import eslesme


class Ilerleme(unittest.TestCase):
    def setUp(self):
        self.t = 0
        self.bayt = 0
        self.hiz = 1
        self.p = SimpleNamespace(poll=lambda: None)
        self.c = SimpleNamespace(p=self.p, w=Path('build'), q=SimpleNamespace(f=None, response=None))

        def saat():
            return self.t

        def beklet(sn):
            self.t += sn

        self.enterContext(patch('bekle.time.monotonic', saat))
        self.enterContext(patch.dict(bekle.__kwdefaults__, saat=saat))
        self.enterContext(patch('bekle.time.sleep', beklet))
        self.enterContext(patch('bekle._saat', return_value=lambda: self.t*self.hiz))
        konuk_izle(self.p, lambda k: [], lambda _: self.bayt)

    def test_yavas(self):
        self.hiz = .25
        self.assertEqual(bekle('geç', lambda: self.t, lambda t: t == 26,
                               sure=12, aralik=1, surec=self.p), 26)
        with self.assertRaises(BeklemeAsimi):
            konak_bekle('hız', lambda: False, sure=12, aralik=1, surec=self.p)
        self.assertEqual(self.t, 38)

    def test_ekran(self):
        # Yalnız yeni eşleşen satırlar. Sonucun kendisi tam hücre olmalı.
        def kare(*_):
            n = min(int(self.t//8)*5+1, 16)
            return 8, 16, bytes(24*n) + b'x'*(24*(16-n))

        with patch('dalga42_masaustu_kahin.screendump', kare):
            y, _ = uygulama_hucre(self.c, 0, 0, ' ', arka=0)
        self.assertEqual(y, 0)
        self.assertAlmostEqual(self.t, 24, delta=.02)

    def test_piksel(self):
        def kare(*_):
            n = min(4, 1+int(self.t//9))
            return 1280, 800, b''.join((b'a' if i < n else b'b')*3840 for i in range(4))

        with patch('piksel139.screendump', kare):
            y, _ = eslesme(self.c, 0, 0, 1, 4, b'a'*12, 'renk')
        self.assertEqual(y, 0)
        self.assertAlmostEqual(self.t, 27, delta=.02)

    def test_sallanma(self):
        def kare(*_):
            n = int(self.t) % 2
            return 1280, 800, b'ab'[n:n+1]*3840 + b'ba'[n:n+1]*3840

        with patch('piksel139.screendump', kare), self.assertRaises(BeklemeAsimi):
            eslesme(self.c, 0, 0, 1, 2, b'a'*6, 'iki satır')
        self.assertAlmostEqual(self.t, 12)

    def test_uart_ekran(self):
        def kare(*_):
            self.bayt = int(self.t//10)
            return 1280, 800, b'aaa' if self.t >= 21 else b'bbb'

        with patch('piksel139.screendump', kare):
            eslesme(self.c, 0, 0, 1, 1, b'aaa', 'seri ilerliyor')
        self.assertAlmostEqual(self.t, 21, delta=.02)

    def test_ilk_istem(self):
        # QMP bağlantısı kurulmadan önce de PL011 ilerleyebilir.
        del self.p.kemgu_iz
        seri = SimpleNamespace(read_bytes=lambda: b'abc>'[:1+int(self.t//8)])
        with patch('bekle._dosya_izle', return_value=None):
            self.assertEqual(ArmKabuk(seri, self.p).bekle(b'>'), b'abc>')
        self.assertAlmostEqual(self.t, 24, delta=.02)

    def test_uzun_acilis(self):
        self.hiz = .2
        self.assertEqual(bekle('PXE', lambda: self.t, lambda t: t == 70, surec=self.p,
                               aralik=1, sure=150, tavan=150), 70)
        self.hiz = 0
        with self.assertRaises(BeklemeAsimi):
            bekle('PXE durdu', lambda: False, surec=self.p, aralik=1, sure=150, tavan=150)
        self.assertEqual(self.t, 85)
