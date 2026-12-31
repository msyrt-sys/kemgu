"""Her bozmayı tek başına derle ve beklenen ekranda reddedildiğini doğrula."""
from pathlib import Path
from tempfile import TemporaryDirectory

from kapi import kapi
from olc231 import olc

BOZ = {
    'simge': ('acilis', 'eğer y<a.y veya y>=a.y+a.yuk veya sol>=a.x+a.gen veya sag<=a.x { ver 0; }',
              'eğer y>=0 { ver 0; }'),
    'menu': ('menu', 'eğer glif!=0 { masa_renkli_harf(ilk,', 'eğer glif==0 { masa_renkli_harf(ilk,'),
    'iz': ('tasi', 'eğer once==renk+1 { ver yanlış; }', 'eğer once!=0 { ver yanlış; }'),
    'harf': ('acilis', 'glif=a.glif;', 'glif=0;'),
    'imlec': ('imlec', 'renk=yuzey_oku(h.imlec,i-x+3,j-y+3);', 'renk=BEYAZ;'),
}


def boz():
    kaynak = olc.oku(olc.KAYNAK)
    with TemporaryDirectory(dir='build', prefix='boz231-') as td:
        p = Path(td)/'masaustu.kem'
        for ad, (olay, eski, yeni) in BOZ.items():
            p.write_text(olc.degis(kaynak, eski, yeni), encoding='utf-8', newline='')
            try:
                kapi(True, p)
            except AssertionError as hata:
                sonuc = hata.args[0]
                if not isinstance(sonuc, tuple) or sonuc[:2] not in ((olay, 'ilk fark'), ('taban RGB', olay)):
                    raise
                print('KIRMIZI', ad, sonuc)
            else:
                raise AssertionError(ad)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler kapalı')
    boz()
