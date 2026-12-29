"""Dalga 198'in tarihsel oranlarını değiştirmeden karşılaştırma sütunlarını üret."""
import argparse
import math
import os
from pathlib import Path
import tempfile

from olc import ISLER, lig, olc

TABLO = Path('docs/drivers/codex202_lig.tsv')
BASLIK = 'iş\tbayt\t198_C_yüzde\tC_ns\ttaban_ns\tyeni_ns\ttaban_C_yüzde\t202_C_yüzde\thızlanma'


def once():
    eski = {}
    for satir in lig.oku('docs/drivers/codex198_lig.tsv').splitlines()[1:]:
        ad, _, _, n, _, _, _, oran, _, _ = satir.split('\t')
        if n != '-':
            eski[ad,int(n)] = oran
    return eski


def satir(ad, n, tarih, c, e, y):
    if not all(math.isfinite(t) and t > 0 for t in (c,e,y)):
        raise ValueError((ad,n,c,e,y))
    return '\t'.join([ad,str(n),tarih,f'{c:.2f}',f'{e:.2f}',f'{y:.2f}',
                      f'{100*c/e:.2f}',f'{100*c/y:.2f}',f'{e/y:.3f}'])


def denetle(metin):
    eski = once()
    kalan = {(ad,n) for ad in ISLER for n in (64,8192,1048576)}
    baslik,*veri = metin.splitlines()
    if baslik != BASLIK:
        raise ValueError(baslik)
    for s in veri:
        ad,n,_,c,e,y,*_ = s.split('\t')
        k = ad,int(n)
        kalan.remove(k)
        if s != satir(*k,eski.get(k,'-'),float(c),float(e),float(y)):
            raise ValueError(s)
    if kalan:
        raise ValueError(kalan)
    print('Lig satırları',len(veri))


def uret(d):
    if hasattr(os,'sched_getaffinity'):
        os.sched_setaffinity(0,{max(os.sched_getaffinity(0))})
        print('CPU',os.sched_getaffinity(0),'yük',os.getloadavg())
    eski = once()
    veri = [BASLIK]
    for ad,n,c,y,e,_ in olc(d,tekrar=5):
        veri.append(satir(ad,n,eski.get((ad,n),'-'),c,e,y))
    return '\n'.join(veri)+'\n'


if __name__ == '__main__':
    lig.sinirla()
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--yaz',action='store_true')
    if p.parse_args().yaz:
        with tempfile.TemporaryDirectory(dir='build',prefix='tablo202-') as td:
            metin = uret(Path(td))
        denetle(metin)
        lig.yaz(TABLO,metin)
    else:
        denetle(lig.oku(TABLO))
