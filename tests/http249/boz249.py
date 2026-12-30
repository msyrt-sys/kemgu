"""Her bozma için ayrı kaynak ve kesin çıkış."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, 'tests/ag196')
from boz import boz

D = Path(__file__).resolve().parent
HTTP = Path('drivers/ag/http.kem')


def denetle(w):
    kod = HTTP.read_text(encoding='utf-8')+'\n'+(D/'sinir.kem.in').read_text(encoding='utf-8')
    boz(w, 'sinir', kod, [
        ('bosluk', 'ara=doğru;', 'ara=yanlış;', 11),
        ('hedef', 'metin_kes(s,4,n-13)', 'metin_kes(s,4,n-14)', 12),
        ('kirp', 'c!=9 ve c!=32', 'c!=32', 13),
        ('ikinci', 'veya metin_uzunluk(h.sunucu)>0', '', 14),
        ('yuksek', 'sade=yanlış;', 'sade=doğru;', 15),
        ('denetim', 'c<32 veya c==127 { ver yanlış;', 'c<32 { ver yanlış;', 16),
        ('boy', 'i==14 ve http_es', 'i==15 ve http_es', 17),
        ('ek', 'r=metin_birlestir(r,ek);', '', 18),
    ])


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler kapalı')
    with TemporaryDirectory(dir='build', prefix='b249-') as td:
        denetle(Path(td))
