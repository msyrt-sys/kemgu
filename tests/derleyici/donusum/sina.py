"""Üreticinin önkoşulları ve birleşim denetimleri."""
import sys
import unittest
from collections import Counter
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'tools/donusum'))
from uret import GIRDI, ISLEM, Deney, belirtec, eslese_cevir, paket, plan


class Uretim(unittest.TestCase):
    def test_korpus(self):
        self.assertGreaterEqual(len(GIRDI), 24)
        for ad in GIRDI:
            belirtec(ad)

    def test_ciftler(self):
        c = Counter()
        for d in plan(91, 21750):
            c.update(combinations(sorted(d.adim), 2))
        self.assertEqual(set(c), set(combinations(sorted(ISLEM), 2)))
        self.assertGreaterEqual(min(c.values()), 50)

    def test_tohum(self):
        self.assertEqual(list(plan(1, 40)), list(plan(1, 40)))
        self.assertNotEqual(list(plan(1, 40)), list(plan(2, 40)))

    def test_kollar(self):
        self.assertEqual(eslese_cevir('eğer x == 3 { a; } değilse eğer x == 4 { b; } değilse { c; }'),
                         'eşleş x { 3 => { a; } 4 => { b; } _ => { c; } }')
        with self.assertRaises(ValueError):
            eslese_cevir('eğer oku() == 3 { a; } değilse eğer x == 4 { b; } değilse { c; }')

    def test_ayirt_edici(self):
        kodlar = [paket([Deney('cg1_mod', (ad,), 1)]) for ad in ISLEM]
        self.assertEqual(len({tuple(k.items()) for k in kodlar}), len(ISLEM))
        self.assertTrue(all('142 % 100' in k['kok'] for k in kodlar))
        self.assertIn('8589934593', kodlar[ISLEM.index('genis')]['kok'])
        self.assertIn('Dizi<Dizi<tam64>>', kodlar[ISLEM.index('icdizi')]['kok'])


if __name__ == '__main__':
    unittest.main()
