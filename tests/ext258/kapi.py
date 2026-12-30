"""Kısa kapı. Uzun zincir ve sürücü bozmaları ayrıca çalışır."""
from dene import Path, TemporaryDirectory, hazirla, buyume, degisim, monotonic
from olc258 import BOY, IS, olc
from rastgele import rastgele

TAVAN = {'oluştur': 8500000, 'taşı': 16500000, 'sil': 8500000}


def denetle(say):
    assert list(say) == [(n, ad) for n in BOY for ad in IS], 'pencere'
    for (n, ad), deger in say.items():
        assert deger > 0, 'boş ölçüm'
        if n == 5000 and ad in TAVAN:
            assert deger <= TAVAN[ad], (ad, deger)


def reddet(say):
    try:
        denetle(say)
    except AssertionError:
        return
    raise AssertionError('sessiz ölçüm bozması')


def kapi():
    if not __debug__:
        raise RuntimeError('Denetimler kapalı')
    bas = monotonic()
    with TemporaryDirectory(dir='build', prefix='k258-') as td:
        w = Path(td)
        tablo = hazirla(w)
        buyume(w)
        degisim(w)
        rastgele(w, 1, 128)
        say = olc(w, tablo)
        denetle(say)
        reddet(dict(list(say.items())[1:]))
        reddet({**say, (1, 'oku'): 0})
        for ad, sinir in TAVAN.items():
            reddet({**say, (5000, ad): sinir+1})
    print('EXT258 OK', len(say), 'pencere', len(TAVAN)+2, 'ölçüm bozması',
          round(monotonic()-bas, 2), 'sn')


if __name__ == '__main__':
    kapi()
