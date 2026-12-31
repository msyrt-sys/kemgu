"""QMP durdurma, görüntü alma ve yeniden başlatma sırası."""
import unittest
from unittest.mock import MagicMock, call, patch

import omur


class Omur(unittest.TestCase):
    def test_iki_islemci(self):
        for kayit in ('HLT=0 HLT=1', 'HLT=1 HLT=0'):
            with self.subTest(kayit=kayit):
                q = MagicMock()
                q.call.side_effect = [None, kayit, None]
                mem = MagicMock()
                self.assertIsNone(omur.durum(False, q, {}, mem))
                mem.assert_not_called()
                self.assertEqual(q.call.call_args_list, [
                    call('stop'), call('human-monitor-command', {'command-line': 'info registers -a'}),
                    call('cont')])

    def test_eksik(self):
        q = MagicMock()
        q.call.side_effect = [None, 'HLT=1', None]
        with self.assertRaisesRegex(AssertionError, 'HLT=1'):
            omur.durum(False, q, {}, None)
        q.call.assert_called_with('cont')

    def test_sizinti(self):
        # Boşta alınan ilk görüntü bağlayıcıdır. Eşitlik tutana kadar okuma yok.
        uart = MagicMock()
        uart.surec.poll.return_value = None
        for fark in (0, 1):
            uart.bekle.side_effect = [f'OMUR210 {n}\nBOS210 100\n[o.elf pid=1 cikis=0]'.encode()
                                      for n in (16, 16, 2000)]
            ornek = [(17, (10, 2, 3)), (34, (10, 2, 3)), (2035, (10, 2+fark, 3))]
            with patch.object(omur, 'durum', side_effect=ornek) as oku:
                if fark:
                    with self.assertRaises(AssertionError):
                        omur.dene(False, None, None, None, uart)
                else:
                    omur.dene(False, None, None, None, uart)
                self.assertEqual(oku.call_count, 3)
