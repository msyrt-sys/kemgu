"""PTY ve Unix seri soketi üzerinden aynı QMP ölçümünü kur."""
from contextlib import contextmanager
import socket
import subprocess

from dalga12_kahin import Qmp
from dalga36_pty_qemu import qemu_pty
from bekle import qmp_baglan
from masaustu_oyna import baglan


@contextmanager
def soket(d, cmd, seri):
    qmp = d/'qmp.sock'
    # QEMU her UART baytını ayrı yazıyor. Konak başka bir işe geçtiğinde
    # dört özet ve istemin tamamı gönderen uçta bekleyebilmeli.
    seri.setsockopt(socket.SOL_SOCKET, socket.SO_SNDBUF, 1 << 20)
    fd = seri.fileno()
    with (d/'qemu.log').open('wb') as log:
        p = subprocess.Popen(['qemu-system-x86_64', *cmd, '-S',
                              '-chardev', f'socket,id=seri,fd={fd}', '-serial', 'chardev:seri',
                              '-qmp', f'unix:{qmp},server=on,wait=off'], pass_fds=(fd,),
                             stdout=log, stderr=subprocess.STDOUT)
        try:
            seri.close()
            with qmp_baglan(qmp, p) as bag, bag.makefile('rwb', buffering=0) as f:
                yield Qmp(f, f)
        finally:
            if p.poll() is None:
                p.kill()
            p.wait()


@contextmanager
def oturum(d, cmd, unix):
    with (d/'seri.jsonl').open('w', encoding='utf-8') as log:
        if not unix:
            with qemu_pty(d, cmd) as (_, q, hedef), baglan(hedef, log) as s:
                yield q, s
            return

        # Denetleyici gerçek yola bağlanır. QEMU'ya bağlı uç devredilir.
        yol = str(d/'seri.sock')
        with socket.socket(socket.AF_UNIX) as dinle:
            dinle.bind(yol)
            dinle.listen(1)
            dinle.settimeout(10)
            with baglan('unix:'+yol, log) as s, dinle.accept()[0] as uc, soket(d, cmd, uc) as q:
                yield q, s
