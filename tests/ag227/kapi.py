"""Kısa ARM kapısı. İkinci mimariyi aynı araçla ölçmek için --pc DİZİN."""
import argparse
from pathlib import Path
import subprocess
import sys
from time import monotonic

from olc227 import IS, mikro

# 2048 bayt, bir vCPU. Üretim kodu, sayaç ve araya giren çekirdek komutları.
TAVAN = {
    True: dict(blok=220, ctr=285, gcm=140, poly=10, aead=55, ssh_y=130, ssh_a=140,
               tls_y=200, tls_a=205, cha_y=125, cha_a=125),
    False: dict(blok=385, ctr=460, gcm=205, poly=13, aead=60, ssh_y=370, ssh_a=375,
                tls_y=260, tls_a=265, cha_y=125, cha_a=125),
}


def gecerli(v, t):
    return v.keys() == t.keys() and all(0 < v[k] <= t[k] for k in t)


def denetle(arm, pc):
    t = TAVAN[arm]
    assert list(t) == IS
    v = mikro(arm, pc)
    assert gecerli(v, t), (v, t)
    for k in t:
        for n in (0, t[k]+1):
            assert not gecerli({**v, k: n}, t), (k, n)
    print('AG227', 'arm64' if arm else 'x86_64', len(v), 'pencere', 2*len(v), 'sayaç bozması')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    p = argparse.ArgumentParser()
    p.add_argument('--pc', type=Path)
    a = p.parse_args()
    bas = monotonic()
    subprocess.run([sys.executable, '-B', Path(__file__).with_name('vektor.py')], check=True, timeout=40)
    denetle(True, None)
    if a.pc:
        denetle(False, a.pc)
    print('AG227 OK', round(monotonic()-bas, 2), 'sn')
