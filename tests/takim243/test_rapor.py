"""Eşli toplam yalnız tamamlanan yeşil çiftlerden oluşur."""
from decimal import Decimal
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tools/kosucu'))
from rapor243 import denetle, esli, tablo


class Rapor(unittest.TestCase):
    def test_ikili(self):
        with TemporaryDirectory(dir='build') as td:
            a, b = Path(td) / 'a', Path(td) / 'b'
            a.mkdir()
            b.mkdir()
            adlar = [f'k{i}' for i in range(30)]
            for d in (a, b):
                for i, ad in enumerate(adlar):
                    kod = 2 if (i == 0 and d == a) or i == 1 else 0
                    is_sn = 4 if d == a else 2
                    (d / (ad + '.log')).write_text(
                        f'çıktı\n{ad}\t1\t2\t{is_sn}\t1\t{4+is_sn}\t3\t2\t1\t{kod}\n', encoding='utf-8')
            veri = list(tablo(adlar, a, b))
            self.assertEqual(esli(veri), [(Decimal(8), Decimal(6))] * 28)
            for bozuk in [veri[:-1], veri[:-1] + [veri[1]], [*veri[:2], veri[1], *veri[3:]]]:
                with self.assertRaises(ValueError):
                    esli(bozuk)
            yol = a / 'k1.log'
            yol.write_bytes(yol.read_bytes() * 2)
            with self.assertRaises(ValueError):
                list(tablo(adlar, a, b))

    def test_sinirlar(self):
        satir = 'ad\t1\t2\t3\t4\t10.002\t5\t2\t1\t0'
        self.assertEqual(denetle('ad', satir), (Decimal('10.002'), '0'))
        for eski, yeni in [('10.002', '10.003'), ('10.002', 'NaN'), ('ad', 'eksik'),
                           ('5\t2\t1', '5\t2\t3'), ('5\t2\t1', '1\t2\t1')]:
            with self.assertRaises(ValueError):
                denetle('ad', satir.replace(eski, yeni))
