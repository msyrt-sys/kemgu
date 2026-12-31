"""Süre eşiği yerine pidfd olayını ve son UART baytını denetle."""
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

KOK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KOK / 'tests/qemu'))
from bekle import BeklemeAsimi, bekle, dosya_bildirimi


@unittest.skipUnless(hasattr(os, 'pidfd_open'), 'Linux pidfd gerekli')
class Cikis(unittest.TestCase):
    def test_sessiz_cikis(self):
        with TemporaryDirectory() as td:
            yol = Path(td) / 'seri'
            yol.touch()
            with subprocess.Popen([sys.executable, '-c', 'input();exit(17)'],
                                  stdin=subprocess.PIPE) as p:
                with patch('os.pidfd_open', wraps=os.pidfd_open) as ac:
                    with dosya_bildirimi(yol, p) as uyan:
                        ac.assert_called_once_with(p.pid)
                        p.stdin.write(b'\n')
                        p.stdin.flush()
                        self.assertEqual(p.wait(timeout=5), 17)
                        # poll(0) yalnız pidfd'yi döndürür, boş UART okunmamalı.
                        with patch('os.read', side_effect=AssertionError('boş UART')):
                            uyan(0)
                with self.assertRaises(BeklemeAsimi) as hata:
                    bekle('sessiz', yol.read_bytes, surec=p, bildirim=yol)
                self.assertEqual(hata.exception.kod, 17)
                yol.write_bytes(b'OK')
                self.assertEqual(bekle('son', yol.read_bytes, surec=p, bildirim=yol), b'OK')

    def test_qmp_yoklama(self):
        with subprocess.Popen([sys.executable, '-c', 'input()'], stdin=subprocess.PIPE) as p:
            try:
                with patch('select.poll') as poll:
                    poll.return_value.poll.return_value = []
                    with dosya_bildirimi(None, p, .002) as uyan:
                        uyan(10)
                    poll.return_value.poll.assert_called_once_with(2)
                with patch('os.pidfd_open', side_effect=OSError):
                    with dosya_bildirimi(None, p) as uyan:
                        self.assertIsNone(uyan)
            finally:
                p.stdin.write(b'\n')
                p.stdin.flush()
