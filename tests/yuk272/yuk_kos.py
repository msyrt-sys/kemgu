"""Dalga 272'nin uzun karşılaştırması. Önce calistir_kem_os_arm ile ortak girdiyi kur."""
import argparse
import os
from pathlib import Path
import subprocess
import sys
from tempfile import mkdtemp
from time import monotonic, strftime

KAPILAR = ('kilavuz137', 'masa_eslik117', 'arm_girdi89', 'onbellek193', 'onbellek197',
           'dizin212', 'arm_masa103', 'bm_x86_usb_ag', 'arm_surucu_ssh')
ALT = {'kilavuz137', 'onbellek193', 'onbellek197', 'dizin212'}


def kos(dizin, ad, tur, islemciler):
    kip = 'yuk' if islemciler else 'bos'
    kimlik = f'{tur}-{ad}-{kip}'
    print(strftime('%T'), kimlik, flush=True)
    komut = ['make', '-j1', 'D84_ARM_HAZIR=1']
    if ad in ALT:
        komut.extend(['-f', 'Makefile', '-f', 'tests/drivers/Makefile.drivers'])
    isci = []
    bas = monotonic()
    try:
        # Her işlemciye bir timeout ve bir işçi. Kapı biterse yük de biter.
        for cpu in islemciler:
            isci.append(subprocess.Popen(['taskset', '-c', str(cpu), 'timeout', '55',
                                          sys.executable, '-c', 'while True: pass']))
        with (dizin / (kimlik+'.log')).open('xb') as f:
            rc = subprocess.call([*komut, 'calistir_'+ad], stdout=f, stderr=subprocess.STDOUT)
        sure = monotonic()-bas
        if any(p.poll() not in (None, 124) for p in isci):
            raise RuntimeError('Yük işçisi erken çıktı')
    finally:
        for p in isci:
            if p.poll() is None:
                p.terminate()
        for p in isci:
            p.wait()
    with (dizin/'sure.tsv').open('a', encoding='utf-8', newline='') as f:
        print(kimlik, rc, round(sure, 3), sep='\t', file=f)
    return rc


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--ek', nargs=3, choices=KAPILAR, help='En uzun üç kapı, yalnız yükte iki tur')
    a = ap.parse_args()
    cpular = sorted(os.sched_getaffinity(0))
    if len(cpular) != 4:
        ap.error('taskset ile dört işlemci seçin')
    if a.ek and len(set(a.ek)) != 3:
        ap.error('Üç ayrı kapı seçin')
    os.environ.update(KEMGU_208_IS='1', SUREC_TUR_ISCISI='1', PYTHONDONTWRITEBYTECODE='1',
                      PYTHONUNBUFFERED='1')
    dizin = Path(mkdtemp(dir='build', prefix='yuk272-'))
    print(dizin, cpular, flush=True)
    hata = 0
    for tur in (range(2, 4) if a.ek else range(1, 6)):
        for ad in a.ek or KAPILAR:
            for islemciler in ([cpular] if a.ek else [[], cpular]):
                hata += kos(dizin, ad, tur, islemciler) != 0
    print('Başarısız kapı sayısı', hata)
    return int(hata != 0)


if __name__ == '__main__':
    sys.exit(main())
