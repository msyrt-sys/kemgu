"""Salt okuma hücrelerinin sırasını ve ara temizliği koru."""
from pathlib import Path
import sys
import unittest
from unittest.mock import Mock, call

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'qemu'))
from surec_kahin import acilislar, ara_denetle, oku


class Acilis(unittest.TestCase):
    def test_sira(self):
        temel = ['baslat', 'dosya', 'buyuk', 'yazma', 'tus-usb', 'tus-ps2',
                 'bolme', 'tekrar', 'dosya', 'yazma']
        for ilk in range(1, 11):
            for adet in (1, 2, 3, 10, 15):
                for ortak in (True, False):
                    gruplar = list(acilislar(ilk, adet, 'matris', ortak))
                    turlar = [(i+j, kip) for i, grup in gruplar for j, kip in enumerate(grup)]
                    self.assertEqual(turlar, [(n, temel[(n-1) % 10]) for n in range(ilk, ilk+adet)])
                    for _, grup in gruplar:
                        if len(grup) > 1:
                            self.assertTrue(ortak)
                            self.assertLessEqual(set(grup), {'baslat', 'dosya', 'buyuk'})
        self.assertEqual(len(list(acilislar(1, 10, 'matris', True))), 8)
        self.assertEqual(list(acilislar(3, 2, 'dosya', True)), [(3, ('dosya',)), (4, ('dosya',))])

    def test_tur(self):
        c = Mock()
        pid = 0
        for kip in ('baslat', 'dosya', 'buyuk'):
            pid = oku(c, kip, '/bin/merhaba.elf', pid + 1)
        self.assertEqual(pid, 5)
        self.assertEqual(c.run.call_count, 5)
        for no, (cagri, ad) in enumerate(zip(c.run.call_args_list,
                ('merhaba', 'merhaba', 'kedi', 'merhaba', 'say'), strict=True), 1):
            self.assertIn(f'/{ad}.elf', cagri.args[0])
            self.assertIn(f'[{ad}.elf pid={no} '.encode(), cagri.args[1])

    def test_temizlik(self):
        c = Mock()
        c.sayi.return_value = 3
        c.bos_cerceve.return_value = 40000
        ara_denetle(c, 40000, 3)
        self.assertEqual(c.run.call_args_list, [
            call('ps -kaynak', b'PID DURUM AD DILIM CPU_US BELLEK FD AGIRLIK\n'),
            call('pwd', b'/ev\n'), call('ls /ram')])
        c.screen.assert_called_once_with()
        with self.assertRaisesRegex(AssertionError, 'çerçeve'):
            ara_denetle(c, 40001, 3)
        with self.assertRaisesRegex(AssertionError, 'süreç'):
            ara_denetle(c, 40000, 2)
