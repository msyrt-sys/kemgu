"""Tek değişiklikli kopyada aynı olumlu ve olumsuz kâhini yeniden çalıştır."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from types import ModuleType
import unittest
from unittest.mock import patch

import test_parca
import test_urun
import parca208
import urun208


class Bozma(unittest.TestCase):
    def reddet(self, modul, eski, yeni, sinama):
        yol = Path(modul.__file__)
        metin = yol.read_text(encoding='utf-8')
        self.assertEqual(metin.count(eski), 1)
        kopya = ModuleType(modul.__name__)
        kopya.__file__ = str(yol)
        exec(compile(metin.replace(eski, yeni), str(yol), 'exec'), vars(kopya))
        if modul is parca208:
            bag = patch.object(test_parca, 'birlikte', kopya.birlikte)
        else:
            bag = patch.object(test_urun, 'urun208', kopya)
        with redirect_stdout(StringIO()):
            temiz = sinama.run()
            with bag:
                bozuk = sinama.run()
        self.assertTrue(temiz.wasSuccessful(), temiz.errors + temiz.failures)
        self.assertFalse(bozuk.errors, bozuk.errors)
        self.assertEqual(len(bozuk.failures), 1, 'Bozma yeşil geçti')
        print('BOZMA208 reddedildi', self._testMethodName)

    def test_atlanan_parca(self):
        self.reddet(parca208, 'dogrula(beklenen(kapi, secim), adlar)', 'pass',
                    test_parca.Parca('test_atlanan'))

    def test_yanlis_anahtar(self):
        self.reddet(urun208, 'list(bayraklar)', '[]', test_urun.Urun('test_anahtar'))

    def test_bayat_urun(self):
        self.reddet(urun208, 'if json.loads(', 'if False and json.loads(',
                    test_urun.Urun('test_bayat'))

    def test_sahte_yesil(self):
        self.reddet(parca208, 'if sonuc is not None:', 'if False:',
                    test_parca.Parca('test_sahte_yesil'))
