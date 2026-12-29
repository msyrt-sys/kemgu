"""İçe aktarım ve konak araçlarını gerçek konaktan bağımsız sına."""
from contextlib import redirect_stdout
from io import StringIO
import os
import runpy
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path[:0] = [str(Path(__file__).resolve().parent), 'tests/qemu', 'tools/kosucu']
import denetle
import konak167 as k
import yerlesim167 as y
from takim import atlama_satirlari


class Sinama(unittest.TestCase):
    def test_betik(self):
        with TemporaryDirectory(dir='build') as d:
            p = Path(d)/'bozuk.py'
            p.write_text('import eksik_modul167\n', encoding='utf-8')
            with self.assertRaisesRegex(ValueError, 'Senaryo yüklenemedi.*eksik_modul167'):
                denetle.yukle(p)
            with self.assertRaisesRegex(ValueError, 'Bilinmeyen QEMU senaryosu'):
                denetle.yukle(p.with_name('yok.py'))

    def test_yerlesim(self):
        kayit = ('1'*40, None, 'GEÇTİ')
        self.assertFalse(y.denetle(None)[0])
        self.assertFalse(y.denetle((*kayit[:2], 'KALDI'))[0])
        with patch.object(y, 'karma', side_effect=['a', 'a', 'b', 'a']):
            self.assertTrue(y.denetle(kayit)[0])
            uygun, ileti = y.denetle(kayit)
            self.assertFalse(uygun)
            self.assertIn('Yerleşim karması değişti', ileti)

    def test_efi(self):
        with TemporaryDirectory(dir='build') as d:
            a, b = (Path(d)/p.name for p in k.EFI_YOLLARI[:2])
            self.assertIsNone(k.efi([a, b]))
            b.touch()
            self.assertEqual(k.efi([a, b]), b)
            a.touch()
            self.assertEqual(k.efi([a, b]), a)

    def test_eksik_arac_girisleri(self):
        # Gerçek girişler eksik önkoşulda, derleme ve konuktan önce dönmeli.
        yollar = ['tools', 'tests/drivers/disk', 'tests/drivers/ag', 'tests/drivers/fs']
        with TemporaryDirectory(dir='build') as kok, patch.object(sys, 'path', [*sys.path, *yollar]), \
                patch.dict(os.environ, KEMGU_TAM_TAKIM='1'), patch.object(k, 'efi', return_value=None), \
                patch('subprocess.Popen', side_effect=AssertionError('Beklenmeyen alt süreç')):
            for betik, arg, eksik, hedef in (
                    ('drivers/gizli/hibrit', [], 'keytool', 'dalga66-hibrit'),
                    ('drivers/gizli/hibrit', [], 'java', 'dalga66-hibrit'),
                    ('qemu/dalga31_arm_parite_kahin', [], 'xorriso', 'calistir_dalga31_arm'),
                    ('qemu/dalga51_arm', [kok], 'ARM EFI', 'dalga51-arm'),
                    ('qemu/dalga53_arm_ilk_acilis', ['build/codegen'], 'ARM EFI', 'dalga53-arm')):
                yol = f'tests/{betik}.py'
                with self.subTest(eksik=eksik, hedef=hedef), redirect_stdout(StringIO()) as cikti, \
                        patch.object(sys, 'argv', [yol, *arg]), \
                        patch.object(k, 'arac', side_effect=lambda ad: None if ad == eksik else ad):
                    with self.assertRaises(SystemExit) as hata:
                        runpy.run_path(yol, run_name='__main__')
                    self.assertEqual(hata.exception.code, 0)
                    satir, = atlama_satirlari(cikti.getvalue().splitlines())
                    self.assertIn(eksik, satir)
                    self.assertIn(hedef, satir)
                    self.assertIn('ATLANDI', satir)

    def test_atlama(self):
        with patch.dict(os.environ, KEMGU_TAM_TAKIM='1'), redirect_stdout(StringIO()) as cikti:
            for ad in ('java', 'keytool', 'xorriso', 'ARM EFI'):
                with self.assertRaises(SystemExit) as hata:
                    k.atla('deneme', ad)
                self.assertEqual(hata.exception.code, 0)
        satirlar = cikti.getvalue().splitlines() + ['[24] UST BELLEK ATLANDI (RAM <= 1 GiB)']
        self.assertEqual(len(list(atlama_satirlari(satirlar))), 4, 'Sessiz atlama')
        self.assertEqual(cikti.getvalue().count('1 atlama'), 4)


if __name__ == '__main__':
    unittest.main()
