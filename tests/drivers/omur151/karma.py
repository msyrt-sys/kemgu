"""Tek masaüstünde 60 sanal dakika. QMP'de kullanıcı ve çekirdek ayrı."""
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import bellek111
from hazirla import UYG, degis, surec_elf
import olc
from sinir import ozet


def derle(w, arm, ad, adet, adim, tahliye):
    p = w/'masaustu.kem'
    s = (UYG/p.name).read_text(encoding='utf-8')
    yer = 'değişken olcum_alani: tam64=masa_olcum_alani(&m);'
    s = degis(s, yer, yer+'''
    eğer olcum_alani!=0 {
        ver karma151(&değişken m,oturumlar,is,erisim,&değişken h,baglam);
    }''')
    s += '\n'+Path(__file__).with_suffix('.kem.in').read_text(encoding='utf-8')
    s += degis(bellek111.BOLUM[0], 'n!=0 ve n!=ISINMA111 ve n!=ISINMA111+ADET111', 'n%300!=0')
    p.write_text(s, encoding='utf-8', newline='')
    elf = w/'k151.elf'
    surec_elf.derle('build/codegen', p, elf, arm=arm)
    return elf


def kos(arm):
    with TemporaryDirectory(dir='build', prefix='k151-') as tmp, patch.object(olc, 'derle', derle), \
         patch.object(olc, 'ISINMA', 300):
        sonuc = olc.kos(Path(tmp).resolve(), arm, ['karma'], 3300, 300, 'bugun',
                        argumanlar={'karma': ' terminal 1'})
    seri, = sonuc.values()
    for alan, v in ozet('karma', '60dk', seri, 3300, 300).items():
        assert v == (0, 0, 0), (alan, v)
    print('KARMA151 OK', len(seri), 'örnek')


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('mimari', choices=('aarch64', 'x86_64'))
    kos(ap.parse_args().mimari == 'aarch64')
