"""Sahte akışta tam tur, bozuk özet, eksik olay onayı ve kapanış."""
import os
import subprocess
import sys
from pathlib import Path

if os.name == 'nt':   # seri koşucu `termios` ister; Windows'ta bildirerek atla
    print('ATLANDI (Windows, termios yok): masa_oyna_test')
    raise SystemExit(0)

from masaustu_oyna import adimlar, oyna


class Akis:
    def __init__(self, hata):
        self.hata = hata
        self.yazilan = []
        self.adim = iter(adimlar())
        self.bekliyor = False

    def komut(self, komut, sure):
        assert not self.bekliyor or komut == 'masa kayit kapat'
        self.yazilan.append(komut)
        if komut == 'ekran ozet':
            ad, _, satirlar = next(self.adim)
            if ad == 'yarım' and self.hata == 'ozet':
                satirlar[2] += b'1'
            v = b'\n'.join(satirlar)
        elif komut.startswith(('masa tus ', 'masa fare ')):
            self.bekliyor = True
            v = b'MASA KUYRUK'
        else:
            v = {'echo H6': b'H6', 'masa kayit ac': b'MASA KAYIT ACIK',
                 'masa kayit kapat': b'MASA KAYIT KAPALI'}[komut]
        return v+b'\nKABUK_HAZIR\n'

    def bekle(self, isaret, sure):
        assert self.bekliyor and isaret == b'MASA ISLENDI\n'
        if self.hata == 'olay':
            raise TimeoutError
        self.bekliyor = False
        return isaret


def dene():
    betik = Path(__file__).resolve().parents[3]/'tools/g6/masaustu_oyna.py'
    r = subprocess.run([sys.executable, '-B', betik], capture_output=True, timeout=10)
    assert r.returncode == 2 and b'--baglanti' in r.stderr
    for hata in (None, 'ozet', 'olay'):
        s = Akis(hata)
        try:
            oyna(s)
        except TimeoutError:
            assert hata == 'olay'
        except ValueError:
            assert hata == 'ozet'
        else:
            assert hata is None
            assert s.yazilan.count('ekran ozet') == 10
            assert 'masa fare 992 10 1' in s.yazilan
            assert 'masa tus 333 0 2 0' in s.yazilan
        assert s.yazilan[-1] == 'masa kayit kapat'


if __name__ == '__main__':
    dene()
