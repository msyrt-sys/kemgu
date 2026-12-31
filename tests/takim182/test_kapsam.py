"""Dökümdeki seri alt yapımın kâhin ve kip çokluğunu koru."""
from collections import Counter
from pathlib import Path
import sys
import unittest

KOK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KOK / 'tools/kapi'))
from make_tarifleri import tarifleri_oku


class Kapsam(unittest.TestCase):
    def test_seri(self):
        t = tarifleri_oku(KOK, 'Makefile', 'tests/drivers/Makefile.drivers')
        eski = 'hizos173 hiz176 hiz179 masa135 kilavuz137 masa139 masa141 surum143 belge154 girdi98'
        # Yeni kapı eklenebilir, eskisi düşemez.
        self.assertLessEqual({'seri182_aygit'} | {'calistir_' + k for k in eski.split()},
                             set(t['calistir_seri_qmp'].onkosullar))
        self.assertFalse(t['calistir_seri_qmp'].komut)
        self.assertEqual(t['seri182_aygit'].komut.count(' _calistir_seri_qmp'), 1)
        aygit = t['_calistir_seri_qmp'].komut
        for ifade in ('tests/drivers/usb/seri_test.kem', 'dalga24_kabuk_harness.sh seri_qmp'):
            self.assertEqual(aygit.count(ifade), 1)
        for ad, beklenen in [
            ('masa141', ['qemu/tus141.py arm', 'qemu/tus141.py ps2 usb',
                         'qemu/masa141.py', 'qemu/ekran141.py']),
            ('surum143', ['surum143/prova.py', 'surum143/kurtarma.py']),
        ]:
            ust = t['calistir_' + ad]
            self.assertFalse(ust.komut)
            alt = set(ust.onkosullar)
            if ad == 'surum143':
                alt.remove('calistir_editor153')
            else:
                for hedef in alt:
                    self.assertIn('calistir_kem_os_arm', t[hedef].onkosullar)
            self.assertEqual(len(alt), len(beklenen))
            self.assertEqual(Counter(t[k].komut.strip().rstrip(')').rsplit('tests/', 1)[-1] for k in alt),
                             Counter(beklenen))
