"""Kuralların tek tek çıkarıldığı bellek içi kopyalar gerçekten kırmızı olmalı."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from types import ModuleType
import unittest
from unittest.mock import patch

import test_evre
import test_olay
import test_paralel
import test_piksel
import test_uretim


class Bozma(unittest.TestCase):
    def reddet(self, test, hedef, eski, yeni, sinif, ad):
        islev = getattr(test, hedef)
        yol = Path(islev.__code__.co_filename)
        metin = yol.read_text(encoding='utf-8')
        self.assertEqual(metin.count(eski), 1, eski)
        kopya = ModuleType(islev.__module__)
        kopya.__file__ = str(yol)
        exec(compile(metin.replace(eski, yeni), str(yol), 'exec'), vars(kopya))
        with redirect_stdout(StringIO()):
            temiz = sinif(ad).run()
            with patch.object(test, hedef, getattr(kopya, islev.__name__)):
                bozuk = sinif(ad).run()
        self.assertTrue(temiz.wasSuccessful(), temiz.errors + temiz.failures)
        self.assertFalse(bozuk.errors, bozuk.errors)
        self.assertEqual(len(bozuk.failures), 1, f'{eski} bozması geçti')

    def test_sira(self):
        self.reddet(test_evre, 'sirala', '[:30]', '[:29]', test_evre.Evre, 'test_sira')

    def test_bekleme(self):
        self.reddet(test_evre, 'evre', 'or not ilerleme', '', test_evre.Evre, 'test_cakisma')

    def test_ir(self):
        self.reddet(test_uretim, 'ir_uret', '(__file__, kaynak, betik)', '(__file__, betik)',
                    test_uretim.Uretim, 'test_ir')

    def test_baslik(self):
        self.reddet(test_uretim, 'c_nesnesi', 'sha256(metin)', 'sha256()',
                    test_uretim.Uretim, 'test_baslik')

    def test_bildirim(self):
        self.reddet(test_olay, 'komut', 'c.ser if es is None else None', 'None',
                    test_olay.Olay, 'test_bolunmus')

    def test_es(self):
        self.reddet(test_olay, 'komut', 'c.ser if es is None else None', 'c.ser',
                    test_olay.Olay, 'test_es')

    def test_bellek(self):
        self.reddet(test_paralel, 'isci_sayisi', 'KONAK_YEDEK + mib', 'mib',
                    test_paralel.Paralel, 'test_kota')

    def test_cekirdek(self):
        self.reddet(test_paralel, 'isci_sayisi', 'min(cpu, pay)', 'pay',
                    test_paralel.Paralel, 'test_kota')

    def test_kayip(self):
        self.reddet(test_paralel, 'kanallar', 'in OLCULER:', 'in OLCULER[:-1]:',
                    test_paralel.Paralel, 'test_eslik')

    def test_rgb(self):
        self.reddet(test_piksel, 'karsilastir', "sys.byteorder ==", "sys.byteorder !=",
                    test_piksel.Piksel, 'test_kanallar')

    def test_guckes(self):
        self.reddet(test_paralel, 'guckes_iscisi', 'min(cpu, sinir)', 'min(cpu, 3)',
                    test_paralel.Paralel, 'test_guckes')

    def test_kesim_sonu(self):
        self.reddet(test_paralel, 'yazma_suruyor', "if b'KESINTI YAZ BITTI", "if False and b'KESINTI YAZ BITTI",
                    test_paralel.Paralel, 'test_kesim_sonu')
