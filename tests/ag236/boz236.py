"""Üretim işlevi, derlenen tekil değişiklikler ve kesin çıkış kodları."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, 'tests/ag196')
from boz import boz

D = Path(__file__).resolve().parent
KABUK = Path('test/ornekler/kem_os_x86_kabuk.kem')


def govde(s, ad):
    i = s.index('işlev '+ad+'(')
    return s[s.rfind('\n', 0, i)+1:s.index('\n}', i)+2]+'\n'


def denetle(w):
    s = KABUK.read_text(encoding='utf-8')
    kod = (D/'oku.kem.in').read_text(encoding='utf-8')+govde(s, 'ks_tcp_oku')
    boz(w, 'oku', kod, [
        ('sahip', 'kxm_o64(a+608)!=k', 'yanlış', 30),
        ('erken', '{ ver -14; }', '{ (*p).rx_boy=0; ver -14; }', 32),
        ('sarma', 'adres+ilk', 'adres+ilk+1', 33),
        ('tuket', 't.rx_boy-adet', 't.rx_boy', 34),
        ('ilan', '(*p).onay=doğru', '(*p).onay=yanlış', 35),
    ])


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler kapalı')
    with TemporaryDirectory(dir='build', prefix='b236-') as td:
        denetle(Path(td))
