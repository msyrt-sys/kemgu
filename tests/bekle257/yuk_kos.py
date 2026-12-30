"""Yalnız elle. Dört CPU'da 12 işçi, aynı CPU'larda kapılara toplam %60 kota."""
from argparse import ArgumentParser
import os
from pathlib import Path
import subprocess
import sys
from tempfile import mkdtemp
from time import monotonic


KAPILAR = ('masa108', 'kilavuz137', 'arm_masa102', 'arm_masa103',
           'gunluk_masa127', 'masa135', 'masa139')


def kos(kapilar):
    # İşçiler ayrı kapsamda kalır. Kotayı ve işlemci kümesini make ile aynı
    # süreçte doğrula, systemd isteğinin başarılı görünmesi tek başına yetmez.
    cpular = sorted(os.sched_getaffinity(0))
    if len(cpular) != 4:
        raise SystemExit('taskset ile tam dört işlemci seçin')
    dizin = Path(mkdtemp(dir='build', prefix='yuk257-'))
    print(dizin, cpular, flush=True)
    isciler = []
    try:
        for _ in range(12):
            isciler.append(subprocess.Popen(['nice', '-n', '10', sys.executable, '-c', 'while True: pass']))
        hata = False
        for ad in kapilar:
            bas = monotonic()
            with (dizin / (ad+'.log')).open('wb') as f:
                kod = subprocess.call(['systemd-run', '--user', '--scope', '-q', '-p', 'CPUQuota=60%', '--',
                                       'taskset', '-c', ','.join(map(str, cpular)), sys.executable,
                                       '-B', __file__, '--kota', ad], stdout=f, stderr=subprocess.STDOUT)
            assert all(p.poll() is None for p in isciler)
            print(ad, f'{monotonic()-bas:.2f} sn', 'rc', kod, 'işçi', len(isciler), flush=True)
            hata |= kod != 0
        return int(hata)
    finally:
        for p in isciler:
            p.terminate()
        for p in isciler:
            p.wait()


def kapi(ad):
    grup = Path('/proc/self/cgroup').read_text(encoding='utf-8').strip().split('::')[1]
    kota = (Path('/sys/fs/cgroup') / grup.lstrip('/') / 'cpu.max').read_text(encoding='ascii')
    sinir, donem = map(int, kota.split())
    assert sinir*5 == donem*3 and len(os.sched_getaffinity(0)) == 4
    print('cpu.max', sinir, donem, 'CPU', sorted(os.sched_getaffinity(0)), flush=True)
    ek = ['-f', 'Makefile', '-f', 'tests/drivers/Makefile.drivers'] if ad in (
        'masa135', 'masa139', 'kilavuz137') else []
    os.execvp('make', ['make', '-j1', *ek, 'calistir_'+ad])


if __name__ == '__main__':
    p = ArgumentParser(description=__doc__)
    p.add_argument('--kota', action='store_true')
    p.add_argument('kapilar', nargs='+', choices=KAPILAR)
    a = p.parse_args()
    if a.kota:
        kapi(*a.kapilar)
    sys.exit(kos(a.kapilar))
