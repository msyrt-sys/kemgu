"""ARM ve PC için olay başına ayrı ELF komut bütçesi."""
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from olc import KAYNAK, eslik, kos, oku

# Sırasıyla ARM64 ve x86_64. TCG 8.2, tek vCPU.
TAVAN = {
    'bos': (7500, 8500), 'tut': (140000, 160000),
    'surukle': (6200000, 7400000), 'uygulama': (8300000, 9200000),
    'belge': (16500000, 18700000), 'yaz': (1900000, 2150000),
    'sayfa': (7200000, 8200000), 'kaydir': (6600000, 7500000),
    'liste': (17500000, 19500000), 'resim': (30000000, 35500000),
}


def ihlal(ad, sat, arm):
    komut, ekran, kopya, alan, adet = sat
    if not 0 < komut <= TAVAN[ad][0 if arm else 1]:
        return 'komut'
    if ad == 'bos':
        if ekran or kopya or alan:
            return 'boş'
    elif not ekran or not alan:
        return 'çizim'
    if ad == 'tut' and ekran > 128:
        return 'çubuk'
    if ad == 'surukle' and alan > 2200000:
        return 'şerit'
    if ad == 'kaydir' and not kopya:
        return 'satır'
    if ad == 'liste' and adet != 1000:
        return 'liste'
    return None


def denetle(sonuc, kare, arm):
    for ad, cift in TAVAN.items():
        sat = sonuc[ad]
        hata = ihlal(ad, sat, arm)
        assert hata is None, (ad, sat, hata)
        assert ihlal(ad, (max(cift)+1, *sat[1:]), arm) == 'komut'
    for ad, i, n, neden in [('bos', 1, 4, 'boş'), ('bos', 3, 4, 'boş'),
                            ('tut', 1, 122968, 'çubuk'), ('surukle', 3, 2275872, 'şerit'),
                            ('kaydir', 2, 0, 'satır'), ('liste', 4, 512, 'liste'),
                            ('belge', 1, 0, 'çizim')]:
        sat = list(sonuc[ad])
        sat[i] = n
        assert ihlal(ad, sat, arm) == neden, (ad, neden)
    tam = kare['yaz']
    try:
        eslik('boz', tam[:-1]+bytes([tam[-1]^1]), tam)
    except AssertionError as exc:
        assert exc.args[0] == ('boz', 'ilk fark', 1279, 799)
    else:
        raise AssertionError('Son piksel farkı görünmedi')
    print('MASA218 OK', len(sonuc), 'olay, komut ve sunum bozmaları, son piksel')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    os.environ['KEMGU_HIZLANDIRICI'] = 'tcg'
    arm = sys.argv[1] == 'arm'
    with TemporaryDirectory(dir='build', prefix='k218-') as td:
        denetle(*kos(Path(td).resolve(), arm, oku(KAYNAK), rgb=True), arm)
