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


def kis(fd, pay, donem):
    # pidfd yalnız bu çağrının QEMU'suna ait. PID yeniden kullanılsa da başkasına sinyal gitmez.
    izle = select.poll()
    izle.register(fd, select.POLLIN)
    try:
        while not izle.poll(pay):
            signal.pidfd_send_signal(fd, signal.SIGSTOP)
            try:
                if izle.poll(donem-pay):
                    return
            finally:
                signal.pidfd_send_signal(fd, signal.SIGCONT)
    except ProcessLookupError:
        return


def baslat(ikili, *args):
    if '-qmp' in args or '-kernel' in args:
        pay = int(os.environ['HIZ170_PAY'])
        donem = int(os.environ['HIZ170_DONEM'])
        with open(os.environ['HIZ170_IZ'], 'a', encoding='utf-8') as f:
            print(os.getpid(), Path(ikili).name, pay, file=f)
        if pay < donem:
            fd = os.pidfd_open(os.getpid())
            if os.fork() == 0:
                # Boru, PTY ve günlük tanıtıcılarını açık tutma.
                os.setsid()
                os.closerange(0, fd)
                os.closerange(fd+1, os.sysconf('SC_OPEN_MAX'))
                kis(fd, pay, donem)
                os._exit(0)
            os.close(fd)
    os.execv(ikili, [ikili, *args])


def kos(komut, paylar, donem):
    with TemporaryDirectory(dir='build', prefix='h170-') as tmp:
        w = Path(tmp).resolve()
        # İki koşu arasında çalışma ağacında değişiklik olsa da aynı sarmalayıcı.
        kaynak = w/'deney.py'
        shutil.copyfile(Path(__file__).resolve(), kaynak)
        for ad in ('qemu-system-x86_64', 'qemu-system-aarch64'):
            ikili = shutil.which(ad)
            if ikili:
                yol = w/ad
                yol.write_text(f'#!{sys.executable}\nimport runpy, sys\n'
                               f'runpy.run_path({str(kaynak)!r})["baslat"]({ikili!r}, *sys.argv[1:])\n',
                               encoding='utf-8', newline='')
                yol.chmod(0o700)
        for pay in paylar:
            iz = w/f'{pay}.txt'
            ortam = dict(os.environ, PATH=str(w)+os.pathsep+os.environ['PATH'], PYTHONDONTWRITEBYTECODE='1',
                         HIZ170_DONEM=str(donem), HIZ170_PAY=str(pay), HIZ170_IZ=str(iz))
            bas = time.monotonic()
            print('HIZ170 başlıyor', pay, '/', donem, 'ms', *komut, flush=True)
            rc = subprocess.run(komut, env=ortam, check=False).returncode
            satirlar = iz.read_text(encoding='utf-8').splitlines() if iz.exists() else []
            print(f'HIZ170 pay={pay}/{donem} QEMU={len(satirlar)} süre={time.monotonic()-bas:.2f} rc={rc}', flush=True)
            if rc or not satirlar:
                return rc or 1
    return 0


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    # 10 ms tikli iki iş 20 ms'de bir aynı sıraya dönebilir. TSC payı
    # sınanıyorsa bununla ortak böleni olmayan bir dönem de seçilebilir.
    p.add_argument('--donem', type=int, default=20)
    p.add_argument('--pay', type=int, default=14)
    p.add_argument('--tek', choices=('hizli', 'yavas'))
    p.add_argument('komut', nargs='+')
    a = p.parse_args()
    if not 0 < a.pay < a.donem:
        p.error('Pay pozitif ve dönemden küçük olmalı')
    paylar = {'hizli': [a.donem], 'yavas': [a.pay]}.get(a.tek, [a.donem, a.pay])
    sys.exit(kos(a.komut, paylar, a.donem))
