"""İlerleme, tersine giden sayaç, süreç çıkışı ve durdurulmuş gerçek konuk."""
import argparse
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
from time import monotonic
from unittest.mock import patch

from bekle import BeklemeAsimi, bekle, konuk_izle, qmp_baglan
from dalga12_kahin import Qmp


def sanal():
    class Surec:
        @staticmethod
        def poll():
            return None

    for hiz, hedef, beklenen in ((.1, 21, 21), (1, 80, 15), (0, 80, 15), (.1, 80, 55)):
        t = [0]
        p = Surec()
        p.kemgu_iz = lambda: t[0]*hiz, lambda _: 0

        def uyku(sn):
            t[0] += sn

        with patch('bekle.time.monotonic', lambda: t[0]), patch('bekle.time.sleep', uyku):
            try:
                bekle('sanal', lambda: t[0], lambda x: x >= hedef, aralik=1, surec=p, saat=p.kemgu_iz[0],
                      ilerleme=lambda x: -x)
            except BeklemeAsimi:
                assert hedef == 80
            else:
                assert hedef == 21
            assert t[0] == beklenen, (hiz, hedef, t)
            t[0] = 0
            # Her on saniyede gelen seri baytı 15 sn durma bütçesini yeniler.
            p.kemgu_iz = lambda: t[0], lambda _: t[0]//10
            assert bekle('seri', lambda: t[0], lambda x: x == 31, aralik=1, surec=p, saat=p.kemgu_iz[0]) == 31
            t[0] = 0
            try:
                bekle('sahte hareket', lambda: t[0], lambda x: False, aralik=1, surec=p, saat=p.kemgu_iz[0])
            except BeklemeAsimi:
                assert t[0] == 55
            else:
                raise AssertionError('Sahte hareket kabul edildi')
            p.poll = lambda: 13
            try:
                bekle('çıkış', lambda: False, surec=p)
            except BeklemeAsimi as hata:
                assert hata.kod == 13 and t[0] == 55
            else:
                raise AssertionError('Çıkış görülmedi')
    print('İlerleme, durma, ters sayaç, sahte hareket ve süreç çıkışı geçti')


def durdur():
    if not shutil.which('qemu-system-x86_64'):
        print('ATLANDI (QEMU yok): durmuş konuk')
        return
    with TemporaryDirectory(dir='build', prefix='dur111-') as td:
        yol = Path(td)/'qmp'
        cmd = ['qemu-system-x86_64', '-S', '-smp', '2', '-display', 'none', '-nic', 'none',
               '-nodefaults', '-no-reboot', '-qmp', f'unix:{yol},server=on,wait=off']
        with subprocess.Popen(cmd) as p:
            try:
                with qmp_baglan(yol, p) as s, s.makefile('rwb', buffering=0) as f:
                    q = Qmp(f, f)
                    konuk_izle(p, q.call, Path(td)/'seri')
                    assert not q.call('query-status')['running']
                    bas = monotonic()
                    try:
                        bekle('durmuş QEMU', lambda: q.call('query-status'),
                              lambda d: d['running'], surec=p, aralik=.25)
                    except BeklemeAsimi as hata:
                        sn = monotonic()-bas
                        assert hata.kod is None and 14 <= sn <= 60, (hata, sn)
                        print(f'Durma sabotajı {sn:.2f} sn, {hata}')
                    else:
                        raise AssertionError('Durmuş QEMU geçti')
            finally:
                p.kill()


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--sanal', action='store_true')
    a = ap.parse_args()
    sanal()
    if not a.sanal:
        durdur()
