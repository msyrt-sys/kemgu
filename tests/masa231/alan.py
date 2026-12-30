"""Üretimdeki hasar hesabı ile tam ve kısmi örtüşme."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, 'tests/masa218')
from piksel import oku, govde, dene, boz


def alan():
    s = oku('test/kullanici/masaustu.kem')
    adlar = ('masa_alt', 'masa_ust', 'masa_dikdortgen', 'masa_hasar_ekle', 'masa_hasar_pencere')
    return ''.join(govde(s, ad) for ad in adlar)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler kapalı')
    with TemporaryDirectory(dir='build', prefix='a231-') as td:
        w = Path(td)
        kod = oku(Path(__file__).with_name('alan.kem.in'))+alan()
        dene(w, 'alan', kod, 0)
        boz(w, kod, 'ortulu', 'bas==0 veya bas==n', 'bas>=0', 61)
        boz(w, kod, 'eksik', 'sag-x,alt-y));\n                x=sag', 'sag-x-1,alt-y));\n                x=sag', 63)
