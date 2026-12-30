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
