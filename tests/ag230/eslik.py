"""Ayrı derlenen kopyalarda bozmalar. Beklenmeyen çıkış başarı değildir."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, 'tests/ag196')
from boz import boz, dene

D = Path(__file__).resolve().parent


def eslik(w):
    yuva = (D/'yuva.kem.in').read_text(encoding='utf-8') + """
işlev masa_profil_saat() -> tam64 { ver 0; }
işlev bildir(ad: metin,bas: tam64) {}
işlev main() -> tam32 { ver kullanici_main(0,0) olarak tam32; }
"""
    boz(w, 'yuva', yuva, [('kayip', 'tcp_al(&değişken y.bag,v,b,0,5);', '', 41)])
    test = (D/'eslik.kem.in').read_text(encoding='utf-8')
    dene(w, 'paket', 'kullan drivers::ag::bayt::{ ag_saglama, ag_saglama_iki, ag_kopyala };\n'
         + test.replace('ADET', '100000'))
    print('100000 paket ve iki tampon eşit')
    kaynak = Path('drivers/ag/bayt.kem').read_text(encoding='utf-8')
    kod = kaynak+'\n'+test.replace('ADET', '128')
    dene(w, 'saglam', kod)
    for ad, eski, yeni, rc in [
            ('sekiz', 'vektor_eleman(x,14)', 'vektor_eleman(x,13)', 33),
            ('bol', 'eğer (n&1)!=0', 'eğer yanlış', 34),
            ('ikinci', 'ag_saglama(b,j,m,0)', 'ag_saglama(b,j,m,ilk)', 34),
            ('aralik', 'ilk>4294967295', 'ilk>4294967296', 30),
            ('gecersiz', 'sag<0 { ver -1;', 'sag<0 { ver 0;', 31),
    ]:
        assert kod.count(eski) == 1, eski
        dene(w, ad, kod.replace(eski, yeni), rc)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    with TemporaryDirectory(dir='build', prefix='es230-') as td:
        eslik(Path(td))
