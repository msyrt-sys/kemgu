"""Dalga 202'nin 90 satırını ve alternatif C aramalarını ölç."""
import argparse
import math
from pathlib import Path
import tempfile

from olcum import ARAMA, YONTEM, lig, olc206, sabitle

TABLO = Path('docs/drivers/codex206_lig.tsv')
BASLIK = ('iş bayt 202_C_yüzde C_yöntemi C_ns taban_ns yeni_ns taban_C_yüzde '
          '206_C_yüzde hızlanma memmem_ns düz_ns').replace(' ', '\t')


def tarih():
    veri = {}
    for s in lig.oku('docs/drivers/codex202_lig.tsv').splitlines()[1:]:
        ad,n,*v = s.split('\t')
        veri[ad,int(n)] = v[-2]
    if len(veri) != 90:
        raise ValueError('Eksik 202 tablosu')
    return veri


def satir(ad,n,once,c,e,y,mem,duz):
    ara = ad in ARAMA
    for v in (c,e,y,mem,duz) if ara else (c,e,y):
        if not math.isfinite(v) or v <= 0:
            raise ValueError((ad,n,v))
    return '\t'.join([ad,str(n),once,YONTEM.get(ad,'kod202' if ad=='metin.kod_noktalari' else '-'),
                      f'{c:.2f}',f'{e:.2f}',f'{y:.2f}',f'{100*c/e:.2f}',f'{100*c/y:.2f}',
                      f'{e/y:.3f}',f'{mem:.2f}' if ara else '-',f'{duz:.2f}' if ara else '-'])


def denetle(metin):
    veri = tarih()
    bas,*satirlar = metin.splitlines()
    if bas != BASLIK:
        raise ValueError(bas)
    for s in satirlar:
        ad,n,_,_,c,e,y,_,_,_,m,d = s.split('\t')
        k = ad,int(n)
        if s != satir(*k,veri.pop(k),float(c),float(e),float(y),
                      *[float(v) if v!='-' else None for v in (m,d)]):
            raise ValueError(s)
    if veri:
        raise ValueError(veri)
    print('Lig 206',len(satirlar),'satır ve 30 ek C ölçümü',flush=True)


def uret(d):
    veri = {}
    for ad,n,c,y,e,_ in olc206(d):
        if (ad,n) in veri:
            raise ValueError((ad,n))
        veri[ad,n] = c,e,y
    tablo = [BASLIK]
    for (ad,n),once in tarih().items():
        ek = [veri.pop((ad+'_'+kip,n))[0] if ad in ARAMA else None for kip in ('memmem','duz')]
        tablo.append(satir(ad,n,once,*veri.pop((ad,n)),*ek))
    if veri:
        raise ValueError(veri)
    return '\n'.join(tablo)+'\n'


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--yaz',action='store_true')
    if p.parse_args().yaz:
        sabitle()
        with tempfile.TemporaryDirectory(dir='build',prefix='tablo206-') as td:
            metin = uret(Path(td))
        denetle(metin)
        lig.yaz(TABLO,metin)
    else:
        denetle(lig.oku(TABLO))
