"""İşçi sayısından bağımsız olarak aynı iki çalıştırıcı ve sekiz sınır."""
from collections import Counter
from pathlib import Path
import sys
from threading import Barrier
from types import SimpleNamespace
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tools/kosucu'))
from paralel233 import isci_sayisi, kanallar


class Paralel(unittest.TestCase):
    def test_kota(self):
        ad = 'calistir_bellek_bitti'
        # Konak yedeği + iş payı + uzun metnin ek belleği.
        gereken = 2048 + 1024 + 1100
        self.assertEqual(isci_sayisi(ad, 2, gereken), 2)
        self.assertEqual(isci_sayisi(ad, 1, gereken), 1)
        self.assertEqual(isci_sayisi(ad, 2, gereken - 1), 1)

    def dene(self, adet, boz):
        gecit = Barrier(adet, timeout=3)
        def kos(komut):
            _, _, yol, kapasite, sayi = komut
            if (kapasite, sayi) == ('0', '16'):
                gecit.wait()
            sinir = int(kapasite) if int(kapasite) > 0 else 16
            kod = 124 if int(sayi) > sinir else 0
            if boz and yol.name == 'cekirdek_kanal' and sayi == '41':
                kod = 0
            return SimpleNamespace(returncode=kod)

        with patch('paralel233.subprocess.run', side_effect=kos) as calistir:
            hata = kanallar(Path('build'), adet)
        beklenen = Counter(('timeout', '3', Path('build') / program, str(k), str(n))
                           for program in ('kanal', 'cekirdek_kanal')
                           for k, sinir in ((0, 16), (-5, 16), (1, 1), (40, 40))
                           for n in (sinir, sinir + 1))
        self.assertEqual(Counter(tuple(c.args[0]) for c in calistir.call_args_list), beklenen)
        return hata

    def test_eslik(self):
        self.assertEqual(self.dene(1, False), [])
        self.assertEqual(self.dene(2, False), [])
        self.assertEqual(self.dene(2, True), ['cekirdek_kanal kapasite=40 ileti=41: çıkış 0 (124 beklenir)'])
