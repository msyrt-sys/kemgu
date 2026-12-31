"""Üretim gövdelerini geçici dizinde derle. Bozma tam beklenen hatayı vermeli."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, 'tests/ag196')
from boz import boz

D = Path(__file__).resolve().parent


def denetle(w):
    s = Path('test/ornekler/kem_os_x86_kabuk.kem').read_text(encoding='utf-8')
    i = s.index('işlev ag_vrx()')
    kod = s[i:s.index('\n}', i)+2]+'\n'+(D/'halka.kem.in').read_text(encoding='utf-8')
    boz(w, 'halka', kod, [
        ('kalan', 'biten=biten+ek;', 'biten=biten;', 31),
        ('engel', 'kem_dma_bariyeri(); biten=', 'biten=', 32),
        ('zil', 'olarak tam32)&1)==0', 'olarak tam32)&0)==0', 33),
        ('tasma', 'ek>ag_vrx_adet-tur', 'ek>ag_vrx_adet', 34),
    ])
    tcp = Path('drivers/ag/tcp.kem').read_text(encoding='utf-8')
    boz(w, 'baslik', tcp+'\n'+(D/'baslik.kem.in').read_text(encoding='utf-8'), [
        ('sagsiz', 'eğer t!=65535 {', 'eğer yanlış {', 61),
        ('aralik', 'eğer kesit<0 veya kesit>65535 {', 'eğer kesit>65535 {', 61),
        ('yarim', 'eğer kesik ve n==yer ve s.tx_ucus>0', 'eğer yanlış', 73),
        ('kilit', 'eğer kesik ve n==yer ve s.tx_ucus>0', 'eğer kesik ve n==yer', 74),
        ('pencere', 'değişken kesik: mantıksal = n>yer;', 'değişken kesik: mantıksal = yanlış;', 73),
    ])


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    with TemporaryDirectory(dir='build', prefix='m213-') as d:
        denetle(Path(d))
