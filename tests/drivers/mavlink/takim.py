"""Bütün seri sınamalarında aynı derleyiciden iki taze çekirdek kullan."""
import sys
from pathlib import Path
from kahin import calisma_dizini, derle, sinama
from qemu66 import cekirdek_derle, CEKIRDEK
from yer import komut
from otp import tuket, cift
from ucus_benzetici import zincir

with calisma_dizini('mav69-') as td:
    w = Path(td)
    cekirdek_derle(w, sys.argv[1], CEKIRDEK)
    imaj = derle(w/'arm', Path(sys.argv[1]), Path('build/kem_os_comb.kem'))
    sinama(w, imaj)
    komut(w)
    for izle in (False, True):
        zincir(w, imaj, izle)
        zincir(w, imaj, izle, bozuk=True)
    tuket(w, imaj)
    cift(w, imaj)
    zincir(w, imaj, False, cok=True)
    for defter in ('ayri', 'ayni'):
        zincir(w, imaj, True, gunluk=defter)
