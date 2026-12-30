"""Süre ve oran kararlarını makine yükünden bağımsız sına."""
import contextlib
import io
import unittest
from unittest.mock import patch

import kapi
from ir import duzenle
from olc import oranlar


def ornek(c=100000, g=100000, k=100000):
    return {'iş': 'deneme', 'çıktı': 42,
            'örnekler': {ad: [[us, 123, 4000, 100]] for ad, us in zip('cgk', (c, g, k))}}


class Kapi(unittest.TestCase):
    def test_iki_tavan(self):
        t = (42, 1.15, 1.15)
        self.assertFalse(kapi.denetle(ornek(k=115000), t))
        self.assertTrue(kapi.denetle(ornek(g=120000, k=115001), t))
        self.assertTrue(kapi.denetle(ornek(c=120000, k=115001), t))

    def test_makine_tavani(self):
        spark, x86 = (kapi.tavanlar(kapi.tavan_yolu(m)) for m in ('aarch64', 'x86_64'))
        self.assertNotEqual(kapi.tavan_yolu('aarch64'), kapi.tavan_yolu('x86_64'))
        self.assertEqual({k: v[0] for k, v in spark.items()}, {k: v[0] for k, v in x86.items()})

    def test_yanlis_sonuc(self):
        with self.assertRaises(ValueError):
            kapi.denetle(ornek(), (41, 1.15, 1.15))

    def test_kisa(self):
        with self.assertRaises(ValueError):
            kapi.uzunluk(ornek(g=50000))
        kapi.uzunluk(ornek(g=50001))

    def test_en_az(self):
        s = ornek()
        s['örnekler']['g'].append([200000, 1, 4000, 100])
        s['örnekler']['k'].insert(0, [150000, 1, 4000, 100])
        self.assertEqual(oranlar(s), [1, 1])

    def test_yuk(self):
        for son, karar in ((100000, False), (116000, True)):
            tekrar = [ornek(k=125000), ornek(k=120000), ornek(k=son)]
            with patch('kapi.olc', side_effect=tekrar):
                with contextlib.redirect_stdout(io.StringIO()):
                    asti, kanit = kapi.sinama(None, 'deneme', 1, (42, 1.15, 1.15))
            self.assertEqual((asti, len(kanit)), (karar, 3))

    def test_yerlesim(self):
        for asim, karar, kac in (([True, False], False, 2), ([True, True, True], True, 3)):
            with patch('kapi.komut') as k, patch.object(kapi.Path, 'write_text'), \
                    contextlib.redirect_stdout(io.StringIO()):
                sira = iter(asim)
                asti, _ = kapi.baska_yerlesim(kapi.KOK, 'deneme', 1, None, lambda *a: (next(sira), [1]))
            self.assertEqual((asti, k.call_count), (karar, kac))

    def test_hizli_konak(self):
        with patch('kapi.olc', side_effect=[ornek(k=30000), ornek(k=30000)]):
            s = kapi.ornek_al(None, 'deneme', 1, 1, 'cgk')
        self.assertEqual(s['paket'], 2)
        self.assertEqual(oranlar(s), [.3, .3])

    def test_ir_eslesme_sayisi(self):
        for girdi in ('', 'iki iki'):
            with self.assertRaises(ValueError):
                duzenle(girdi, [('iki', 'tek', 1)])
        self.assertEqual(duzenle('iki', [('iki', 'tek', 1)]), 'tek')


if __name__ == '__main__':
    unittest.main()
