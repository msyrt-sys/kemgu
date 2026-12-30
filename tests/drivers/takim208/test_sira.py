"""Sıralama kapı çokluğunu ve önkoşulları korumalı."""
from pathlib import Path
import sys
import unittest

KOK = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(KOK/'tools/kosucu'))
from benzet208 import tarama
from make_tarifleri import Tarif, tarifleri_oku
from takim182 import benzet
from uzun_once import sirali_hedefler


class Sira(unittest.TestCase):
    def test_kritik(self):
        t = {'test_tumu': Tarif(('kisa', 'uzun', 'orta'), 0, ''),
             'uzun': Tarif(('ortak',), 0, ''), 'orta': Tarif(('ortak',), 0, ''),
             'kisa': Tarif((), 0, ''), 'ortak': Tarif((), 0, '')}
        sn = dict(ortak=1, uzun=10, orta=5, kisa=3)
        _, sira = sirali_hedefler(t, None, sure=sn, yuva=2)
        self.assertEqual(sira, ('uzun', 'orta', 'kisa'))
        on = {ad: set(t[ad].onkosullar) for ad in sn}
        self.assertEqual(benzet(sn, on, dict.fromkeys(sn, (1, 1)), 2, 2,
                               oncelik=tarama(t, sira)), 11)

    def test_kume(self):
        t = tarifleri_oku(KOK)
        once, sonra = sirali_hedefler(t, None, yuva=10)
        self.assertCountEqual(once, sonra)
        self.assertEqual(set(tarama(t, once)), set(tarama(t, sonra)))

    def test_olcum_tek_basina(self):
        from kabul import istek, TOPLAM, SESSIZ
        from bellek import tablo_oku
        t = tarifleri_oku(KOK)
        _, sonra = sirali_hedefler(t, None, yuva=10)
        for ad in ('calistir_arm_zaman_orani', 'calistir_arm_smp_paralel', 'calistir_arm_smp_kilit'):
            self.assertIn(ad, SESSIZ)
            self.assertGreater(sonra.index(ad), sonra.index('calistir_bm_x86_boru'))
            pay = istek(ad, {}, tablo_oku())
            self.assertEqual(pay[0], TOPLAM)
            self.assertEqual(benzet({ad: 2, 'komsu': 3}, {ad: set(), 'komsu': set()},
                                    {ad: pay, 'komsu': (1, 1)}, 2, 8192), 5)
