"""İlk kare ve uygulama başına TCG komutları, dolu yığın ve tepe sınırları."""
import sys

import olc248

# 1280×800, tek vCPU. Sırasıyla ARM64 ve x86_64. Üst sınırları
# olc248.py --tur 1000 çıktısından yukarı yuvarla, duvar saatini kullanma.
KOMUT = {
    'masa': (10500000, 11500000),
    'terminal': (6200000, 6800000),
    'dosyalar': (8500000, 9300000),
    'belge': (9350000, 10200000),
    'resim': (7800000, 8600000),
    'ayar': (8800000, 9600000),
    'izle': (8650000, 9450000),
}
# x86 GOP kipleri için fazladan (2560-1280)*32*4 bayt.
DOLU = (950000, 1100000, 1300000, 1430000, 1630000, 1760000, 1820000)
TEPE = (950000, 1100000, 1430000, 1500000, 1700000, 1820000, 1900000)


def denetle(satir, arm):
    assert list(satir) == list(KOMUT) == list(olc248.OLAY)
    ek = 0 if arm else (2560-1280)*32*4
    for ad, dolu, tepe in zip(satir, DOLU, TEPE, strict=True):
        n, b, t = satir[ad]
        assert 0 < n <= KOMUT[ad][not arm], (ad, 'komut', n)
        assert 0 < b <= dolu+ek, (ad, 'dolu', b)
        assert b <= t <= tepe+ek, (ad, 'tepe', t)


def reddet(islem, neden):
    try:
        islem()
    except AssertionError as e:
        assert neden in e.args[0], e
    else:
        raise AssertionError(('Bozma geçmedi', neden))


def boz(satir, arm):
    an = [(i, i+1) for i in range(2*len(satir)+1)]
    olc248.zamanlar(an)
    reddet(lambda: olc248.zamanlar(an[1:]), 'işaret sırası')
    reddet(lambda: olc248.zamanlar(an[:2]+[an[1]]+an[3:]), 'işaret sırası')
    reddet(lambda: olc248.zamanlar([(0, 2)]+an[1:]), 'saat sırası')
    for ad, sat in satir.items():
        for i, adim in enumerate(('komut', 'dolu', 'tepe')):
            bozuk = list(sat)
            bozuk[i] *= 2
            reddet(lambda: denetle({**satir, ad: bozuk}, arm), adim)
    dizi = [(i, 1024, 2048) for i in range(1001)]
    olc248.duz(dizi, 1000)
    reddet(lambda: olc248.duz(dizi[:-1], 1000), 'kapanış sırası')
    for son in [(1000, 1040, 2048), (1000, 1024, 2064)]:
        reddet(lambda: olc248.duz(dizi[:-1]+[son], 1000), 'kapanışta değişim')


if __name__ == '__main__':
    if not __debug__ or sys.argv[1:] not in (['arm'], ['pc']):
        raise RuntimeError('Denetimler açık, hedef arm veya pc olmalı')
    arm = sys.argv[1] == 'arm'
    sonuc = olc248.kos(arm, tur=1000)
    denetle(sonuc, arm)
    boz(sonuc, arm)
    print('MASA248 OK', sys.argv[1], '7 ölçüm, 1000 aç-kapa, 27 bozma')
