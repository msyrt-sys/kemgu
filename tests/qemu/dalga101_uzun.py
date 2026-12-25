"""Aynı üretim deneylerini sıralı olarak en az sekiz saat yinele."""
from time import monotonic

from dalga101 import kisa
from dalga101_smp import matris as arm
from dalga101_x86 import matris as x86


def uzun(saniye):
    bas = monotonic()
    tur = 0
    while monotonic()-bas < saniye:
        kisa('arm')
        arm()
        kisa('x86')
        x86()
        tur += 1
        print(f'D101 tur={tur} süre={monotonic()-bas:.1f} sn', flush=True)


if __name__ == '__main__':
    uzun(8*3600)
