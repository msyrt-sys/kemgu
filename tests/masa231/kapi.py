"""Tabandaki QMP ekranları ve iki mimarinin bağımsız komut tavanları."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from tempfile import TemporaryDirectory
from pathlib import Path
import sys
from unittest.mock import patch

import olc231
import dizi

# ARM64, x86_64, iki konukta da sunulacak en çok piksel.
TAVAN = {
    'acilis': (7600000, 8300000, 1024000),
    'tut': (140000, 150000, 22),
    'tasi': (5150000, 5600000, 297944),
    'birak': (15000, 15000, 0),
    'imlec': (20000, 20000, 28),
    'menu': (190000, 170000, 63600),
    'kapat': (1400000, 1500000, 63600),
    'belge': (11000000, 12000000, 550360),
    'sayfa': (4900000, 5400000, 77568),
    'kaydir': (4500000, 5000000, 78208),
    'metinde': (25000, 25000, 28),
    'kenar': (24000, 24000, 22),
}


def denetle(ad, sat, mim):
    n, piksel, alan = sat
    if not 0 < n <= TAVAN[ad][mim]:
        return 'komut'
    if not 0 <= piksel <= TAVAN[ad][2] or (piksel == 0) != (ad == 'birak'):
        return 'sunum'
    if (alan == 0) != (ad in ('imlec', 'metinde', 'kenar', 'menu', 'birak')):
        return 'arka plan'


def kapi(arm, dosya=olc231.olc.KAYNAK):
    mim = 0 if arm else 1
    olc = olc231.olc
    taban = [s.split('\t') for s in olc.oku(Path(__file__).with_name('taban.tsv')).splitlines()]
    assert [s[0] for s in taban] == list(olc231.OLAY) == list(TAVAN)
    eski = {s[0]: s[1+mim] for s in taban}
    gorulen = []
    eslik = olc.eslik

    def kare(ad, yeni, tam):
        eslik(ad, yeni, tam)
        assert sha256(yeni).hexdigest() == eski[ad], ('taban RGB', ad, sha256(yeni).hexdigest())
        if not gorulen:
            bozuk = yeni[:-1]+bytes([yeni[-1]^1])
            assert sha256(bozuk).hexdigest() != eski[ad]
            try:
                eslik(ad, bozuk, tam)
            except AssertionError as hata:
                assert hata.args[0] == (ad, 'ilk fark', 1279, 799)
            else:
                raise AssertionError('Son piksel değişimi yakalanmadı')
        gorulen.append(ad)

    with patch.object(olc, 'eslik', kare):
        sonuc = olc231.kos(arm, True, dosya)
    assert gorulen == list(sonuc) == list(TAVAN)
    for ad, sat in sonuc.items():
        n, p, a = sat
        assert not denetle(ad, sat, mim), (ad, sat, denetle(ad, sat, mim))
        assert denetle(ad, (TAVAN[ad][mim]+1, p, a), mim) == 'komut'
        assert denetle(ad, (n, TAVAN[ad][2]+1, a), mim) == 'sunum'
        assert denetle(ad, (n, p, int(not a)), mim) == 'arka plan'
    assert olc231.boyut(1572864) and not olc231.boyut(1572865)
    print('MASA231 OK', len(sonuc), 'ekran, taban RGB ve tam çizim, 36 eşik bozması')


if __name__ == '__main__':
    if not __debug__ or sys.argv[1:] not in (['arm'], ['pc']):
        raise RuntimeError('Denetimler açık, hedef arm veya pc olmalı')
    arm = sys.argv[1] == 'arm'
    if arm:
        # İkinci ELF ayrı dizinde hazırlanır. İki QEMU asla çakışmaz.
        with TemporaryDirectory(dir='build', prefix='d231-') as td, ThreadPoolExecutor(1) as isci:
            w = Path(td).resolve()
            elf = isci.submit(dizi.hazirla, w)
            kapi(True)
            dizi.kos(w, elf.result())
    else:
        kapi(False)
