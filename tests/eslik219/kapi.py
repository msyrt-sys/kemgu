"""Kısa kapı ve isteğe bağlı uzun deney. Uzun deney hiçbir takımın önkoşulu değildir."""
import argparse
from collections import Counter
from pathlib import Path
import tempfile
from time import monotonic

from boz import kirmizi
from dene import dene, hazirla
from hedef import KURALLAR, hedef, panikler
from iz import canli, gerekli, isaretle, say
from mimari import hedef_izleri
from sinir import sinirlar
from uretec import BOY, uret


def olc(d, ps):
    ps = sorted(ps, key=lambda p: p.panik)
    acik, kapali = dene(d, ps)
    ir = isaretle(acik, ps)[0]
    giren = canli(d, acik, ps)
    x86 = hedef_izleri(d, ps, acik, kapali)
    if any(p.kural for p in ps):
        eksik = {(p.no, p.kural) for p in ps if p.kural} - giren
        if eksik:
            raise ValueError(('Hızlı kol çalışmadı', sorted(eksik)))
    return ir, giren, x86


def kos(d, uzun):
    bas = monotonic()
    hazirla(d)
    toplam = [Counter(), Counter(), Counter()]
    gorulen = set()

    def ekle(ps):
        for p in ps:
            if p.no in gorulen:
                raise ValueError(('Tekrar', p.no))
            gorulen.add(p.no)
        izler = olc(d, ps)
        for tablo, iz in zip(toplam, izler):
            tablo.update(say(iz))
        return izler[1]

    for i in range(0, BOY if uzun else 128, 256):
        ekle([uret(j) for j in range(i, i + (256 if uzun else 128))])
        if uzun:
            print(len(gorulen), 'eşit', round(monotonic()-bas, 2), flush=True)
    # Kapı için ilk iki tohum. Uzun deneyde en az ölçülen üç kurala yeniden yönel.
    ps = [hedef(k, z) for i, k in enumerate(KURALLAR)
          for z in range(2 + (i % 4 if uzun else 0))]
    ps += list(sinirlar()) + panikler()
    can = ekle(ps)
    gerekli(ps, can)
    print('1. tur', len(gorulen), 'program', toplam[1], flush=True)
    if uzun:
        for tur in (2, 3):
            az = sorted(KURALLAR, key=lambda k: toplam[1][k])[:3]
            ekle([hedef(k, z) for k in az for z in range(10*tur, 10*tur+10)])
            print(tur, 'hedef', az, len(gorulen), toplam[1], flush=True)
    kirmizi(d)
    for ad, tablo in zip(('IR', 'canlı', 'x86_64'), toplam):
        print(ad, ' '.join(f'{k}={tablo[k]}' for k in KURALLAR))
    sure = monotonic()-bas
    if not uzun and sure > 60:
        raise ValueError(('Kapı süre bütçesi aşıldı', sure))
    print('Eşlik 219 geçti', len(gorulen), 'program × 4, 3 panik, 9 bozma', round(sure, 2), 'sn')


if __name__ == '__main__':
    sec = argparse.ArgumentParser(description=__doc__)
    sec.add_argument('--uzun', action='store_true')
    with tempfile.TemporaryDirectory(dir='build', prefix='eslik219-') as td:
        kos(Path(td), sec.parse_args().uzun)
