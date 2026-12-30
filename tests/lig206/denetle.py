"""64 B ve 8 KiB komut tavanları, taban eşliği ve derlenebilir bozmalar."""
from pathlib import Path
import tempfile
import time

import boz
import esle
import say
import tablo206
from olcum import lig

# python3 -B tests/lig206/say.py ile ölçülen 206 toplamları ve yaklaşık %8 pay.
TAVAN = {
    'json.yaz': (550,44000),
    'metin.cift': (965,11650),
    'metin.indeks': (415,11500),
    'metin.son_indeks': (60,60),
    'metin.bul_tum': (615,11700),
    'metin.degistir_ilk': (470,11550),
    'metin.kod_noktalari': (2000,209000),
    'sirali.birlestir_sirali': (2380,275000),
    'obek.obek_kur': (1120,181000),
    'dizi.esit_mi': (520,47000),
    'temel/karsilastir.dizi_esit_mi': (515,47000),
    'temel/karsilastir.dizi_karsilastir': (535,53200),
    'regex.derle': (7120,819200),
    'istatistik.ist_en_sik': (1390,102500),
}


def komut(d):
    kalan = {(ad,n,kol) for ad,_ in tablo206.tarih() for n in (64,8192)
             for kol in ('taban','206')}
    bas,*satirlar = lig.oku(say.TABLO).splitlines()
    if bas != say.BASLIK:
        raise ValueError(bas)
    for s in satirlar:
        ad,n,kol,*v = s.split('\t')
        kalan.remove((ad,int(n),kol))
        if len(v)!=6 or min(map(int,v))<0 or sum(map(int,v[:-1]))!=int(v[-1]):
            raise ValueError(s)
        if kol == '206' and ad in TAVAN and not 0 < int(v[-1]) <= TAVAN[ad][(64,8192).index(int(n))]:
            raise ValueError(s)
    if kalan:
        raise ValueError(kalan)
    beklenen = {(ad,n):t for ad,cift in TAVAN.items() for n,t in zip((64,8192),cift)}
    toplam = len(beklenen)
    for ad,n,kol,v in say.say(d,eski=False):
        if ad in TAVAN and not 0 < sum(v) <= beklenen.pop((ad,n)):
            raise ValueError((ad,n,kol,v,sum(v)))
    if beklenen:
        raise ValueError(beklenen)
    print('LLVM tavanı',toplam,flush=True)


if __name__ == '__main__':
    bas = time.monotonic()
    lig.sinirla()
    tablo206.denetle(lig.oku(tablo206.TABLO))
    with tempfile.TemporaryDirectory(dir='build',prefix='lig206-') as td:
        d = Path(td)
        esle.dene(d,1024)
        komut(d)
        boz.dene(d)
    print(f'LIG206 OK {time.monotonic()-bas:.1f} sn')
