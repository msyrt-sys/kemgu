"""Üreticinin önkoşulları ve birleşim denetimleri."""
import sys
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'tools/donusum'))
from kapi import karar
from kapsam import ADET, TOHUM, kapsam
from kos import beklenen, kontrol, sapma
from kucult import ayir, parcalar
from uret import GIRDI, ISLEM, TUR, Deney, belirtec, eslese_cevir, paket, plan


class Uretim(unittest.TestCase):
    def test_korpus(self):
        self.assertGreaterEqual(len(GIRDI), 24)
        for ad in GIRDI:
            belirtec(ad)

    def test_ciftler(self):
        self.assertEqual(len(kapsam(plan(TOHUM, TUR))), len(ISLEM)**2)
        c = kapsam(plan(TOHUM, ADET))
        self.assertEqual(len(c), len(ISLEM)**2)
        self.assertGreaterEqual(min(c.values()), 50)
        self.assertEqual(c['genis', 'bol'], c['bol', 'genis'])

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


class Karsilastirma(unittest.TestCase):
    def test_paket(self):
        d = Deney('cg_kapanis_donus', ('tip',), 1)
        self.assertEqual(beklenen([d]), (42, b'1\n2\n'))
        self.assertEqual(beklenen([d, d]), (0, b'1\n2\n42\n1\n2\n42\n'))

    def test_sinif(self):
        sonuc = {'duz': (42, b''), 'tahliye': (42, b'x'), 'esik0': 'sinyal -6'}
        self.assertEqual(set(sapma(sonuc, (42, b''))), {'tahliye/fark', 'esik0/coktu'})
        for sinif in ['clang', 'ret', 'derleyici']:
            self.assertEqual(sapma({sinif: 'a'}, (0, b'')), {sinif: 'a'})

    def test_kontrol(self):
        for fark in (1, 2, 3):
            d = Deney('01_merhaba', ('alan', 'esad', 'bol'), fark)
            k = paket([d])
            self.assertEqual(ayir(k), paket([kontrol(d)]))
            self.assertNotEqual(k, ayir(k))
            k['md0_1'] = k['md0_1'].replace('yapı Kutud0_1 ', 'yapı Diger ')
            self.assertEqual(k, ayir(k))

    def test_budama(self):
        self.assertIn('son', list(parcalar('işlev a() { eğer doğru { ver 1; } }son')))

    def test_karar(self):
        ds = [Deney('01_merhaba', ('esad',), 3)]*68
        h = dict(no=0, kip='duz', asan=False, adim=('esad',), sapma={'ret': 'T009,T009,T012,T017'})
        with redirect_stdout(StringIO()):
            self.assertEqual(karar(ds, {}, []), 0)
            self.assertEqual(karar(ds, {}, [h]), 1)
        self.assertRaises(ValueError, karar, ds[1:], {}, [])


if __name__ == '__main__':
    unittest.main()
