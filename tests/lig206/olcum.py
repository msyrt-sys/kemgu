"""Aynı yerel derleyici ve aynı girdiler, yalnız kitaplık sürümü değişir."""
from pathlib import Path
import os
import sys
import tempfile

KOK = Path(__file__).resolve().parent
sys.path.insert(0, str(KOK.parent / 'lig202'))
import olc
from olc import lig

lig.TABAN = '522b410ae9a18f978e6f37015c48f206d808d707'


ARAMA = ['metin.indeks','metin.son_indeks','metin.bul_tum','metin.degistir_ilk','metin.cift']
YONTEM = dict(zip(ARAMA, ['strchr','strrchr','strchr','strchr','strstr']))


def kur(d, grup, isler, **ayar):
    ek = '#define LIG206 1\n#include "../lig202/karsilik.h"\n'
    if grup == 'metin':
        ek += '#include "../lig206/karsilik.h"\n'
    return lig.kur(d, grup, isler, baslik_ek=ek, **ayar)


def olc206(d, desen='.'):
    # Her alternatif de aynı KEMGU çıktısıyla doğrulanır.
    for i, ad in enumerate(ARAMA):
        k, _, tur, girdi = lig.IS[ad]
        for kip, adim in enumerate(('memmem','duz')):
            ad2 = ad+'_'+adim
            lig.IS[ad2] = k, f'DON(ara206(b,s,{i},{kip}));', tur, girdi
            if ad2 not in olc.ISLER:
                olc.ISLER.append(ad2)
    yield from olc.olc(d, desen, tekrar=5, kurucu=kur)


def sabitle():
    lig.sinirla()
    if hasattr(os, 'sched_getaffinity'):
        os.sched_setaffinity(0, {max(os.sched_getaffinity(0))})
        print('CPU', os.sched_getaffinity(0), 'yük', os.getloadavg(), flush=True)


if __name__ == '__main__':
    sabitle()
    with tempfile.TemporaryDirectory(dir='build', prefix='olc206-') as td:
        for ad, n, c, y, e, _ in olc206(Path(td), sys.argv[1]):
            print(ad,n,c,e,y,round(100*c/y,2),round(e/y,3),flush=True)
