"""Tek kuralı bozan kaynak kopyasıyla asıl sınamanın kırmızıya döndüğünü gör."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from types import ModuleType
import sys
import unittest
from unittest.mock import patch

import test_acilis
import test_evre
import test_imaj
import test_nesne
import test_rapor


class Bozma(unittest.TestCase):
    def reddet(self, modul, ad, eski, yeni, sinama):
        islev = getattr(modul, ad)
        yol = Path(islev.__code__.co_filename)
        kaynak = yol.read_text(encoding='utf-8')
        self.assertEqual(kaynak.count(eski), 1, eski)
        kopya = ModuleType(islev.__module__)
        kopya.__file__ = str(yol)
        exec(compile(kaynak.replace(eski, yeni), str(yol), 'exec'), vars(kopya))
        with redirect_stdout(StringIO()), patch.object(modul, ad, getattr(kopya, ad)):
            sonuc = sinama.run()
        self.assertFalse(sonuc.errors, sonuc.errors)
        self.assertEqual(len(sonuc.failures), 1, eski)

    def test_kapanis(self):
        self.reddet(test_evre, 'paylastir', 'i > son:', 'i >= son:', test_evre.Evre('test_iki_konuk'))

    @unittest.skipUnless(sys.platform.startswith('linux'), 'Linux süreç ağacı')
    def test_yardimci(self):
        self.reddet(test_evre, 'izle', 'yapraklar=konuklar', 'yapraklar=None',
                    test_evre.Evre('test_yardimci'))

    def test_kirmizi_cift(self):
        self.reddet(test_rapor, 'esli', "g['önce'][1] == g['sonra'][1] == '0'",
                    "g['sonra'][1] == '0'", test_rapor.Rapor('test_ikili'))

    def test_imaj(self):
        self.reddet(test_imaj.imaj243, 'paylas', '(k, ozet(v))', 'ozet(v)',
                    test_imaj.Imaj('test_bilesenler'))

    def test_tur(self):
        self.reddet(test_acilis, 'acilislar', 'n += len(grup)', 'n += len(grup) + 1',
                    test_acilis.Acilis('test_sira'))

    def test_temizlik(self):
        self.reddet(test_acilis, 'ara_denetle', 'c.bos_cerceve() == bos, "ortak', 'True, "ortak',
                    test_acilis.Acilis('test_temizlik'))

    @unittest.skipUnless(sys.platform.startswith('linux'), 'Linux nesne paylaşımı')
    def test_nesne(self):
        self.reddet(test_nesne.deney_nesne, 'derle', 'ozet.update(hashlib.sha256(veri).digest())',
                    'pass', test_nesne.Nesne('test_kimler_paylasir'))
