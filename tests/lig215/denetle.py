"""Gerçek C karşılıkları, taban eşliği ve her gövde için tek taraflı bozma."""
from pathlib import Path
import tempfile
import time

from esle import KOD, BOZ, dene
from olcum import GRUP, lig, olc


def denetle(s):
    bas, *veri = s.splitlines()
    if bas != 'iş\tbayt\tC_ns\ttaban_ns\tson_ns\tC/son_%\ttaban/son':
        raise ValueError(bas)
    kalan = {(ad,n) for liste in GRUP.values() for ad in liste.split() for n in (64,2048,32768)}
    for satir in veri:
        ad,n,c,e,y,oran,hiz = satir.split('\t')
        kalan.remove((ad,int(n)))
        c,e,y = map(float,(c,e,y))
        if not (0 < min(c,e,y) and max(c,e,y) < float('inf') and
                oran == f'{100*c/y:.2f}' and hiz == f'{e/y:.3f}'):
            raise ValueError(satir)
    if kalan:
        raise ValueError(kalan)
    return len(veri)


if __name__ == '__main__':
    bas = time.monotonic()
    lig.sinirla()
    s = lig.oku('docs/drivers/codex215_lig.tsv')
    n = denetle(s)
    for bozuk in (s.rsplit('\n',2)[0],s+s.splitlines()[1]+'\n',
                  s.replace(s.splitlines()[1],s.splitlines()[1]+'1',1)):
        try:
            denetle(bozuk)
        except (KeyError,ValueError):
            continue
        raise ValueError('Bozuk tablo kabul edildi')
    print('KIRMIZI eksik, yinelenen ve yanlış oranlı satır')
    with tempfile.TemporaryDirectory(dir='build',prefix='kapi215-') as td:
        d = Path(td)
        olc(d,'.')
        for grup in KOD:
            dene(d,grup,2048,True)
    print('LIG215 OK',n,'ölçüm,',sum(map(len,BOZ.values())),'bozma,',round(time.monotonic()-bas,1),'sn')
