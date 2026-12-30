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
            birlikte('kurulum', dict(arm=bekle, x86=bekle))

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
                    birlikte('kurulum', dict(arm=lambda: None, x86=kirmizi))
                with self.assertRaisesRegex(ValueError, '17'):
                    birlikte('kurulum', dict(arm=lambda: None, x86=lambda: 17))
                with self.assertRaisesRegex(ValueError, 'Parçalar'):
                    birlikte('kurulum', {})

    def test_atlanan(self):
        from parca208 import beklenen, ps2_turlari
        self.assertEqual(sum(n for _, n in ps2_turlari()), 10)
        self.assertEqual(len(beklenen('arm_ag', ('c', 'self'))), 8)
        self.assertEqual(len(beklenen('akis184', 'abcde')), 6)
        with self.assertRaisesRegex(ValueError, 'Parçalar'):
            birlikte('ps2', {'1': lambda: None, '6': lambda: None})

    def test_ic_havuz(self):
        biten = []

        def son():
            self.assertEqual(biten, ['arm'])

        with patch.dict(os.environ, KEMGU_208_IS='2'):
            birlikte('kurulum', dict(x86=son, arm=lambda: biten.append('arm')), son='x86')
