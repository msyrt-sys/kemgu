"""Gerçek C karşılıkları, taban eşliği ve her gövde için tek taraflı bozma."""
from pathlib import Path
import argparse
import math
import tempfile
import time

from esle import KOD, BOZ, dene
from olcum import BOYLAR, GRUP, lig, olc, yuk


def denetle(s):
    bas, *veri = s.splitlines()
    if bas != 'iş\tbayt\tC_ns\ttaban_ns\tson_ns\tC/son_%\ttaban/son':
        raise ValueError(bas)
    kalan = {(ad,yuk(ad,n)) for liste in GRUP.values() for ad in liste.split() for n in BOYLAR}
    for satir in veri:
        ad,n,c,e,y,oran,hiz = satir.split('\t')
        kalan.remove((ad,int(n)))
        c,e,y = map(float,(c,e,y))
        if not (all(math.isfinite(t) and t>0 for t in (c,e,y)) and
                oran == f'{100*c/y:.2f}' and hiz == f'{e/y:.3f}'):
            raise ValueError(satir)
    if kalan:
        raise ValueError(kalan)
    return len(veri)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--olcum', nargs='+', help='Eşlik gruplarını make ayrı çalıştırır')
    gruplar = p.parse_args().olcum
    if gruplar is not None and (len(gruplar) != len(KOD) or set(gruplar) != KOD.keys()):
        raise ValueError('Lig215 eşlik grupları farklı')
    bas = time.monotonic()
    lig.sinirla()
    for dalga in (215, 226):
        s = lig.oku(f'docs/drivers/codex{dalga}_lig.tsv')
        n = denetle(s)
        for bozuk in (s.rsplit('\n',2)[0],s+s.splitlines()[1]+'\n',
                      s.replace(s.splitlines()[1],s.splitlines()[1]+'1',1)):
            try:
                denetle(bozuk)
            except (KeyError,ValueError):
                continue
            raise ValueError('Bozuk tablo kabul edildi')
        print(dalga, n, 'satır · KIRMIZI eksik, yinelenen ve yanlış oranlı satır')
    with tempfile.TemporaryDirectory(dir='build',prefix='kapi215-') as td:
        d = Path(td)
        olc(d,'.')
        if gruplar is not None:
            print(n, 'ölçüm')
            raise SystemExit(0)
        for grup in KOD:
            dene(d,grup,2048,True)
    print('LIG215 OK',n,'ölçüm,',sum(map(len,BOZ.values())),'bozma,',round(time.monotonic()-bas,1),'sn')
