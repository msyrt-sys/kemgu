"""QMP ilerlerken vCPU'yu gerçekten durdur. Uzun PXE tavanı hatayı saklamamalı."""
from io import StringIO
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from time import monotonic
import unittest

from bekle import BeklemeAsimi, qmp_baglan
from dalga12_kahin import Qmp
from seri257 import YankiliHat


class Durma(unittest.TestCase):
    def test_durmus_qemu(self):
        from yuk.uzun107 import baglan
        with TemporaryDirectory(dir='build', prefix='dur257-') as d:
            yol = Path(d)/'qmp'
            seri = Path(d)/'uart'
            cmd = ['qemu-system-x86_64', '-S', '-nodefaults', '-display', 'none',
                   '-nic', 'none', '-no-reboot', '-serial', f'unix:{seri},server=on,wait=off',
                   '-qmp', f'unix:{yol},server=on,wait=off']
            with subprocess.Popen(cmd) as p:
                try:
                    with qmp_baglan(yol, p) as s, s.makefile('rwb', buffering=0) as f:
                        q = Qmp(f, f)
                        with baglan('unix:'+str(seri), StringIO()) as hat:
                            c = YankiliHat(hat, p, q.call)
                            q.call('cont')
                            self.assertTrue(q.call('query-status')['running'])
                            q.call('stop')
                            self.assertFalse(q.call('query-status')['running'])
                            bas = monotonic()
                            with self.assertRaises(BeklemeAsimi) as hata:
                                c.bekle(sure=150)
                            sn = monotonic()-bas
                            self.assertIsNone(hata.exception.kod)
                            self.assertIn('etkin=', hata.exception.son_durum)
                            self.assertFalse(q.call('query-status')['running'])
                            self.assertTrue(14 <= sn < 60, sn)
                            print(f'QMP stop, {sn:.2f} sn, {hata.exception}', flush=True)
                finally:
                    p.kill()
