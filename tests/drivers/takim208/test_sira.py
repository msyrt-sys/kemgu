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

    def test_bellek(self):
        from kabul import agirliklar, istek
        from bellek import tablo_oku
        for ad in ('kurulum_komutlari', 'calistir_bm_x86_ekran_fare_bolum_ps2',
                   'calistir_kem_os_arm_ag', 'calistir_bm_x86_boru'):
            self.assertEqual(istek(ad, agirliklar(), tablo_oku()), (2, 2048))

    def test_olcumler(self):
        from tempfile import TemporaryDirectory
        from sureler import takim_tohumu
        with TemporaryDirectory(dir=KOK/'build') as td:
            yol = Path(td)/'sure.tsv'
            ornek = ('hedef\tsn\tkatman\tsonra_sn\n'
                     'a\t4\tkök\t2\nb\t3\talt\t-\nc\t1\tkök\t-\n')
            yol.write_text(ornek, encoding='utf-8')
            self.assertEqual(takim_tohumu(yol, yeni=False), dict(a=4, c=1))
            self.assertEqual(takim_tohumu(yol), dict(a=2, c=1))
            yol.write_text(ornek+'c\t1\tkök\t-\n', encoding='utf-8')
            with self.assertRaises(ValueError):
                takim_tohumu(yol)

    def test_profil(self):
        import json
        from tempfile import TemporaryDirectory
        from profil import birlestir
        with TemporaryDirectory(dir=KOK/'build') as td:
            for i in (1, 2):
                veri = dict(kapi='deney', cpu={}, duvar={}, yazilan=0, cpu_sn=i, sure=2*i)
                (Path(td)/f'{i}.json').write_text(json.dumps(veri), encoding='utf-8')
            profil = birlestir(Path(td))['deney']
            self.assertEqual((profil['cpu_sn'], profil['olcum_sn']), (3, 6))
