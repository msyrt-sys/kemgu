"""Ölçümde bir aralık iki sütuna eklenmez, hatalı kapı başarılı sayılamaz."""
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tools/kosucu'))
from evre233 import evre, olc, seri, sirala


class Evre(unittest.TestCase):
    def test_sira(self):
        liste = sirala()
        self.assertEqual(len(dict(liste)), 30)
        self.assertEqual(liste, sorted(liste, key=lambda x: -x[1]))
        self.assertIn('surum143_prova', dict(liste))

    def test_cakisma(self):
        self.assertEqual(evre({'llvm', 'qemu'}, True, False), 'derleme')
        self.assertEqual(evre({'qemu'}, True, False), 'açılış')
        self.assertEqual(evre({'qemu'}, False, False), 'bekleme')
        self.assertEqual(evre({'sleep'}, False, True), 'bekleme')
        self.assertEqual(evre({'qemu'}, False, True), 'denetim')

    @unittest.skipUnless(sys.platform.startswith('linux'), 'Linux süreç ağacı')
    def test_seri(self):
        with TemporaryDirectory(dir='build') as td:
            yol = Path(td) / 'seri'
            for kip in (f'file:{yol}', 'stdio', 'none'):
                komut = [sys.executable, '-c', "import os; os.write(2, b'!'); input()", '-serial', kip]
                with yol.open('wb') as f, subprocess.Popen(komut, stdin=subprocess.PIPE, stdout=f,
                                                           stderr=subprocess.PIPE) as p:
                    try:
                        self.assertEqual(p.stderr.read(1), b'!')
                        self.assertEqual(seri(str(p.pid)), None if kip == 'none' else yol.resolve())
                    finally:
                        p.communicate(b'\n', timeout=3)

    def test_cikis(self):
        rc, sure, *konuk = olc([sys.executable, '-c', 'raise SystemExit(17)'])
        self.assertEqual(rc, 17)
        self.assertEqual(konuk, [0, 0, 0])
        self.assertGreater(sure[-1], 0)
        self.assertAlmostEqual(sum(sure[:-1]), sure[-1])

    def test_rapor(self):
        # Tarihsel ölçüm, ağırlık dosyasının gelecek sürümlerinden bağımsızdır.
        from decimal import Decimal

        def denetle(satirlar):
            self.assertEqual(len(satirlar), 30)
            self.assertEqual(len({s[0] for s in satirlar}), 30)
            son = Decimal('Infinity')
            for ad, agirlik, *sureler, kod in satirlar:
                self.assertTrue(ad.isidentifier())
                self.assertIn(kod, ('0', '2'))
                self.assertEqual(len(sureler), 5)
                self.assertTrue(0 < Decimal(agirlik) <= son)
                son = Decimal(agirlik)
                *evreler, toplam = map(Decimal, sureler)
                self.assertGreater(toplam, 0)
                self.assertGreaterEqual(min(evreler), 0)
                self.assertLessEqual(abs(sum(evreler) - toplam), Decimal('0.0025'), ad)

        yol = Path(__file__).resolve().parents[2] / 'docs/drivers/codex233_evre.tsv'
        baslik, *veri = [s.split('\t') for s in yol.read_text(encoding='utf-8').splitlines()]
        self.assertEqual(baslik, ['kapı', 'ağırlık_sn', 'derleme_sn', 'açılış_sn',
                                 'bekleme_sn', 'denetim_sn', 'toplam_sn', 'çıkış'])
        denetle(veri)
        with self.assertRaises(AssertionError):
            denetle(veri[:-1] + [veri[0]])
        veri[0][-2] = str(Decimal(veri[0][-2]) + 1)
        with self.assertRaises(AssertionError):
            denetle(veri)
