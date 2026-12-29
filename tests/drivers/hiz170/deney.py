"""Linux'ta aynı kâhini normal ve işlemci payı kısılmış QEMU ile seri çalıştır."""
import argparse
import os
from pathlib import Path
import select
import shutil
import signal
import subprocess
import sys
from tempfile import TemporaryDirectory
import time


def kis(fd, pay):
    # pidfd yalnız bu çağrının QEMU'suna ait. PID yeniden kullanılsa da başkasına sinyal gitmez.
    izle = select.poll()
    izle.register(fd, select.POLLIN)
    try:
        while not izle.poll(pay):
            signal.pidfd_send_signal(fd, signal.SIGSTOP)
            try:
                if izle.poll(20-pay):
                    return
            finally:
                signal.pidfd_send_signal(fd, signal.SIGCONT)
    except ProcessLookupError:
        return


def baslat(ikili, *args):
    if '-qmp' in args or '-kernel' in args:
        pay = int(os.environ['HIZ170_PAY'])
        with open(os.environ['HIZ170_IZ'], 'a', encoding='utf-8') as f:
            print(os.getpid(), Path(ikili).name, pay, file=f)
        if pay < 20:
            fd = os.pidfd_open(os.getpid())
            if os.fork() == 0:
                # Boru, PTY ve günlük tanıtıcılarını açık tutma.
                os.setsid()
                os.closerange(0, fd)
                os.closerange(fd+1, os.sysconf('SC_OPEN_MAX'))
                kis(fd, pay)
                os._exit(0)
            os.close(fd)
    os.execv(ikili, [ikili, *args])


def kos(komut, paylar):
    with TemporaryDirectory(dir='build', prefix='h170-') as tmp:
        w = Path(tmp).resolve()
        for ad in ('qemu-system-x86_64', 'qemu-system-aarch64'):
            ikili = shutil.which(ad)
            if ikili:
                yol = w/ad
                yol.write_text(f'#!{sys.executable}\nimport runpy, sys\n'
                               f'runpy.run_path({str(Path(__file__).resolve())!r})["baslat"]({ikili!r}, *sys.argv[1:])\n',
                               encoding='utf-8', newline='')
                yol.chmod(0o700)
        for pay in paylar:
            iz = w/f'{pay}.txt'
            ortam = dict(os.environ, PATH=str(w)+os.pathsep+os.environ['PATH'], PYTHONDONTWRITEBYTECODE='1',
                         HIZ170_PAY=str(pay), HIZ170_IZ=str(iz))
            bas = time.monotonic()
            print('HIZ170 başlıyor', pay, '/ 20 ms', *komut, flush=True)
            rc = subprocess.run(komut, env=ortam, check=False).returncode
            satirlar = iz.read_text(encoding='utf-8').splitlines() if iz.exists() else []
            print(f'HIZ170 pay={pay}/20 QEMU={len(satirlar)} süre={time.monotonic()-bas:.2f} rc={rc}', flush=True)
            if rc or not satirlar:
                return rc or 1
    return 0


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--pay', type=int, default=14, choices=range(1, 20))
    p.add_argument('--tek', choices=('hizli', 'yavas'))
    p.add_argument('komut', nargs='+')
    a = p.parse_args()
    sys.exit(kos(a.komut, {'hizli': [20], 'yavas': [a.pay]}.get(a.tek, [20, a.pay])))
