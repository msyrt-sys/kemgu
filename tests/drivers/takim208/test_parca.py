"""Eksik veya çift parça ve beklenmeyen çıkış hiçbir kipte başarı olamaz."""
from pathlib import Path
import os
import sys
from threading import Barrier
import unittest
from unittest.mock import patch

KOK = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(KOK/'tests/qemu'))
from parca208 import birlikte, dogrula


class Parca(unittest.TestCase):
    def test_es_zamanli(self):
        bulus = Barrier(2, timeout=5)

        def bekle():
            bulus.wait()

        with patch.dict(os.environ, KEMGU_208_IS='2'):
            birlikte('deney', dict(sol=bekle, sag=bekle))

    def test_eksik(self):
        dogrula(('a', 'b'), ['b', 'a'])
        for biten in ([], ['a'], ['a', 'a'], ['a', 'b', 'c']):
            with self.assertRaisesRegex(ValueError, 'Parçalar'):
                dogrula(('a', 'b'), biten)

    def test_sahte_yesil(self):
        def kirmizi():
            raise RuntimeError('alt deney')

        for n in ('1', '2'):
            with patch.dict(os.environ, KEMGU_208_IS=n):
                with self.assertRaisesRegex(RuntimeError, 'alt deney'):
                    birlikte('deney', dict(sol=lambda: None, sag=kirmizi))
                with self.assertRaisesRegex(ValueError, '17'):
                    birlikte('deney', dict(sol=lambda: None, sag=lambda: 17))
                with self.assertRaisesRegex(ValueError, 'Parçalar'):
                    birlikte('deney', {})
