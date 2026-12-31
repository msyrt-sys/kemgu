"""lig.py'nin sakladığı bloklardan en pahalı kesitleri yan yana getir."""
from pathlib import Path
import json
import sys
from itertools import zip_longest

from lig import SONUC, oku


def kesit(p):
    veri = json.loads(oku(p))
    toplam = sum(kez*len(blok) for kez, blok in veri)
    # Birden çok kısa blokta bölünen koşullar da görülsün.
    ilk = sorted(range(len(veri)), key=lambda i: -veri[i][0]*len(veri[i][1]))[:4]
    for i in sorted(ilk):
        kez, blok = veri[i]
        yield f'B{i} × {kez} · {100*kez*len(blok)/toplam:.2f}%'
        yield from blok
        yield ''


if __name__ == '__main__':
    d = Path(sys.argv[1])
    print('# Büyük boyda sıcak AArch64 blokları\n')
    print('Her tarafta dinamik komut sayısı en yüksek dört temel blok, dosya sırasıyla.')
    print('Yüzde paydası o programın kendi komutlarıdır. Satırlar aynı işi yapmak zorunda değildir.')
    print('Blok numaraları etiketlerden bağımsız, sıfırdan başlar.\n')
    adlar = sys.argv[2:] or list(SONUC)
    for ad in adlar:
        print('##', ad, max(SONUC[ad]))
        print()
        print('```text')
        print('C'.ljust(46), 'KEMGU')
        for c, k in zip_longest(*(kesit(d/(ad+x+'.json')) for x in 'CK'), fillvalue=''):
            print((c.ljust(46)+' '+k).rstrip())
        print('```')
        if ad != adlar[-1]:
            print()
