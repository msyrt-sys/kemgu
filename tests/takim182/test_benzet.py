"""Karşı örnekler küçük ve sonucu elle hesaplanabilir tutulsun."""
from pathlib import Path
import sys
import unittest

KOK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KOK / 'tools/kapi'))
from takim182 import (Kayit, PARCALAR, SERI, agirliklar, benzet,
                      seri_parcala, tarifleri_oku)


class Benzetim(unittest.TestCase):
    def test_plan(self):
        sure = dict(a=3, b=6, c=4, d=2)
        on = {k: set() for k in sure}
        pay = dict.fromkeys(sure, (1, 1))

        def hesap(j, mib=16):
            return benzet(sure, on, pay, j, mib)

        self.assertEqual(hesap(1), 15)
        # 6 + 2 ve 4 + 3. Alfabetik seçimde 3 + 4 ve 6 + 2 de
        # aynı sonucu verebilir, bu yüzden uzun işin ardına d'yi bağla.
        self.assertEqual(hesap(2), 8)
        on['d'] = {'b'}
        self.assertEqual(hesap(2), 8)
        self.assertEqual(hesap(4), 8)
        self.assertEqual(hesap(4, 1), 15)
        on['d'] = set()
        self.assertEqual(hesap(4), 6)
        pay['a'] = (12, 1)
        self.assertEqual(hesap(4), 9)
        pay['b'] = (1, 16)
        self.assertEqual(hesap(4), 13)
        with self.assertRaisesRegex(ValueError, 'sığmıyor'):
            hesap(4, 15)
        on.update(a={'b'}, b={'a'})
        with self.assertRaisesRegex(ValueError, 'Döngü'):
            hesap(4)

    def test_uzun_once(self):
        sure = dict(a=1, b=1, c=1, d=3)
        on = {k: set() for k in sure}
        pay = dict.fromkeys(sure, (1, 1))
        self.assertEqual(benzet(sure, on, pay, 2, 2), 3)
        self.assertEqual(benzet(dict(a=1, b=1, c=1), dict(a=set(), b=set(), c={'a', 'b'}),
                                 pay, 2, 2), 2)

    def test_bekleyen_yuva(self):
        # b diğer iki işle de sığmaz. Yuva tutarsa c, a ile örtüşemez.
        sure = dict(a=6, b=3, c=2)
        pay = dict(a=(3, 1), b=(10, 1), c=(3, 1))
        on = dict.fromkeys(sure, set())
        self.assertEqual(benzet(sure, on, pay, 2, 3), 9)
        self.assertEqual(benzet(sure, on, pay, 2, 3, yuva_tut=True), 11)

    def test_iki_bicim(self):
        alt = tarifleri_oku(KOK, 'Makefile', 'tests/drivers/Makefile.drivers')
        ust = Kayit(SERI, 0, 100, 0)
        plan = agirliklar()
        eski, yeni = [], []
        for ad, parcalar in PARCALAR.items():
            for n, parca in enumerate(parcalar, 1):
                eski.insert(0, Kayit(ad, n * 10, n * 10 + n, 0))
                yeni.append(Kayit(parca, n * 10, n * 10 + n, 0))
        ortak = [Kayit('calistir_' + ad, 1, 2, 0)
                 for ad in 'editor153 masa135 masa139 kilavuz137 belge154 girdi98 x86ilkel253 bekle257 yuk272'.split()]
        ortak.extend([Kayit('calistir_masa135', 80, 82, 0),
                      Kayit('calistir_masa135', 110, 120, 0),
                      Kayit('_calistir_seri_qmp', 3, 4, 0)])

        def ayir(satirlar):
            return seri_parcala(ortak + satirlar, ust, plan, alt)

        self.assertEqual(ayir(eski), ayir(yeni))
        parca = ayir(eski)
        self.assertEqual(parca['surum143_prova'], 2)
        self.assertEqual(parca['masa141_ekran'], 4)
        self.assertEqual(parca['calistir_masa135'], 3)
        self.assertEqual(parca['seri182_aygit'], 1)
        self.assertNotIn('_calistir_seri_qmp', parca)
        with self.assertRaises(ValueError):
            ayir(eski[:-1])
        with self.assertRaises(ValueError):
            ayir(eski + yeni)
