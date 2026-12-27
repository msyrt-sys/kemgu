"""İmzalı PXE, yeniden bağlanabilen seri uç ve salt okunur aygıt sayaçları."""
import argparse
from contextlib import contextmanager
from pathlib import Path
import os
import socket
import subprocess
from tempfile import TemporaryDirectory

from pxe107 import konuk, sizinti
from masa_soket import Qmp, qmp_baglan
from yuk.masa108 import kos, baglan
from yuk.uzun107 import olc, hizmet_ac, hizmet_kapat, tekrar, istek


@contextmanager
def seri(d, cmd, unix):
    yol = str(d/'seri.sock')
    with (d/'qemu.log').open('wb') as cikti, (d/'seri.jsonl').open('w', encoding='utf-8') as log:
        p = subprocess.Popen(['qemu-system-x86_64', *cmd, '-S',
                              '-serial', f'unix:{yol},server=on,wait=off',
                              '-qmp', f'unix:{d}/qmp.sock,server=on,wait=off'],
                             stdout=cikti, stderr=subprocess.STDOUT)
        try:
            with qmp_baglan(d/'qmp.sock', p) as b, b.makefile('rwb', buffering=0) as f:
                q = Qmp(f, f)
                with baglan('unix:'+yol, log) as s:
                    yield q, s
        finally:
            if p.poll() is None:
                p.kill()
            p.wait()


def kopar(s):
    with socket.socket(fileno=os.dup(s.seri.fd)) as uc:
        uc.shutdown(socket.SHUT_RDWR)


def kesinti(s, adres):
    pid = hizmet_ac(s)
    istek(adres)
    kopar(s)
    r = tekrar(lambda: olc(s, pid))
    assert s.kopma == 1 and r['soket'] == 1
    istek(adres)
    hizmet_kapat(s, pid)
    print('107 aynı dinleyiciye iki istek, bir kopma OK')
    # Yarım kalan masaüstü turunu, iki dosya yaratıldıktan sonra kes.
    komut = s.komut

    def kes(satir, **kw):
        if satir == 'cat /ram/b':
            s.komut = komut
            kopar(s)
        return komut(satir, **kw)
    s.komut = kes


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--sure', type=int, default=0)
    p.add_argument('--gen', type=int, choices=[1024, 1920])
    a = p.parse_args()
    for kip in ((1024, 768), (1920, 1080)):
        if a.gen and kip[0] != a.gen:
            continue
        with TemporaryDirectory(dir='build', prefix='m108-') as td:
            with konuk(Path(td).resolve()/'w', kip=kip, oturum_ac=seri) as (s, adres):
                kesinti(s, adres)
                kayit = kos(s, a.sure, kip)
                assert s.kopma >= 2
                if kayit:
                    sizinti(kayit)
        print('MASA108', kip, 'OK')
