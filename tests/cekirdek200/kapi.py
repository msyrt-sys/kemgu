"""Tek vCPU, birim iş başına değil tam sayaç penceresi başına sınır."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from time import monotonic

from imaj197 import bagla
from olc200 import IS, MASA, arm_olc, denetle, elfler, kaynak, oku, pc_olc

# Üç açılış ve kesme payı. Saat hızına veya konak yüküne eşik koyma.
TAVAN = {
    'arm': (1300000, 300000, 5500000, 810000, 2050000, 6000, 3000,
            1950000, 950000, 2400000, 2050000, 650000),
    'pc': (1800000, 9000, 21000000, 1300000, 12500000, 7500, 4000,
           1900000, 1200000, 2300000, 1850000, 150000),
}


def sinir(ad, sayi):
    assert sayi.keys() == IS.keys()
    for k, t in zip(IS, TAVAN[ad], strict=True):
        assert 0 < sayi[k] < t, (ad, k, sayi[k], t)


def bozmalari_dene(ad, sayi, v):
    # Tam tavana değen, sıfırlanan bir pencere geçemez.
    for k, t in zip(IS, TAVAN[ad], strict=True):
        for deger in (0, t):
            try:
                sinir(ad, dict(sayi, **{k: deger}))
            except AssertionError:
                continue
            raise AssertionError((ad, k, deger))
    for i in range(1, 5):
        k = f'resim{i}'
        try:
            denetle(dict(v, **{k: v[k] ^ 1}))
        except AssertionError:
            continue
        raise AssertionError((ad, k))


def dene(ad):
    bas = monotonic()
    with TemporaryDirectory(dir='build', prefix='k200-') as td:
        w = Path(td).resolve()
        arm = ad == 'arm'
        s = kaynak(arm, oku(MASA))
        elf = elfler(w, arm, s)
        if arm:
            v, sayi, _ = arm_olc(w/'q', elf, None, Path('build/kem_os.img'), True)
        else:
            bagla(w/'imaj')
            v, sayi, ilk = pc_olc(w/'q', elf, w/'imaj')
            assert 100000000 < ilk < 2000000000, ilk
        denetle(v)
        sinir(ad, sayi)
        bozmalari_dene(ad, sayi, v)
        print('CEKIRDEK200 OK', ad, len(sayi), 'pencere, 4 ekran', round(monotonic()-bas, 2), 'sn')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    dene(sys.argv[1])
