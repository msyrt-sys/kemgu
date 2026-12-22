"""Bölüm kopyasında delik, kaydırılmış başlangıç ve kısa kaynağı denetle."""
from io import BytesIO
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tests/qemu'))
from dalga12_imaj import BLOK_BOYU, kopyala


class Seyrek(unittest.TestCase):
    def setUp(self):
        td = self.enterContext(TemporaryDirectory(dir='build'))
        self.yol = Path(td)/'parca.fat'
        self.boy = 17*BLOK_BOYU+512
        with self.yol.open('wb') as f:
            f.write(b'x'*512)
            f.seek(512+6*BLOK_BOYU-2)
            f.write(b'abcd')
            f.seek(512+self.boy-1)
            f.write(b'zy')
        self.beklenen = self.yol.read_bytes()[512:-1]

    def karsilastir(self):
        hedef = BytesIO()
        hedef.write(b'on')
        kopyala(hedef, self.yol, 1, sektor=self.boy//512)
        self.assertEqual(hedef.tell(), 2+self.boy)
        hedef.write(b'son')
        self.assertEqual(hedef.getvalue(), b'on'+self.beklenen+b'son')

    def test_kaydirilmis(self):
        self.karsilastir()
        # Dosya sistemi veri konumu aramayı desteklemese de aynı çıktı.
        with patch.object(os, 'SEEK_DATA', 12345, create=True):
            self.karsilastir()

    def test_son_bos(self):
        with self.yol.open('wb') as f:
            f.truncate(self.boy+512)
        self.beklenen = bytes(self.boy)
        self.karsilastir()
        with self.assertRaises(AssertionError):
            kopyala(BytesIO(), self.yol, 1, sektor=self.boy//512+1)
