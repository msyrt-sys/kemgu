"""Kalibrasyon örneklerini ve aynı ikililerle tekrarlanan kapıyı özetle."""
import argparse
import json
import sys
from collections import Counter
from pathlib import Path

from kapi import denetle, tavanlar, uzunluk
from olc import isler, KIP, oku, sure


def olcumler(veri):
    if [s['iş'] for s in veri] != list(isler()):
        raise ValueError('Kalibrasyon eksik veya sırası farklı')
    print('iş', 'kip', 'n', 'çıktı', 'kullanıcı_µs', 'sistem_µs', 'yayılım_%',
          'tepe_KiB', 'ikili_B', 'tabana_oran', sep='\t')
    for s in veri:
        uzunluk(s)
        for k in KIP:
            zaman, sistem, bellek, boy = zip(*s['örnekler'][k])
            if len(zaman) < 3 or len(set(boy)) != 1:
                raise ValueError(s['iş'])
            print(s['iş'], k.upper(), s['n'], s['çıktı'], ','.join(map(str, zaman)),
                  ','.join(map(str, sistem)), f'{100*(max(zaman)/min(zaman)-1):.2f}',
                  max(bellek), boy[0], f'{min(zaman)/sure(veri[0], "c"):.6f}', sep='\t')


def turlar(satirlar):
    tavan = tavanlar()
    boylar = isler()
    sayac = Counter()
    ilk, son = set(), set()
    gorulen = set()
    for tur, ad, asti, kayit in satirlar:
        if (tur, ad) in gorulen or not kayit:
            raise ValueError((tur, ad))
        gorulen.add((tur, ad))
        for s in kayit:
            uzunluk(s)
            if ad != s['iş'] or s['n'] != boylar[ad][0]:
                raise ValueError(ad)
        if denetle(kayit[0], tavan[ad]):
            ilk.add(tur)
            sayac[ad] += 1
        if (len(kayit) > 3 or (asti and len(kayit) != 3)
                or not all(denetle(s, tavan[ad]) for s in kayit[:-1])):
            raise ValueError('Doğrulama sayısı hatalı')
        if asti != denetle(kayit[-1], tavan[ad]):
            raise ValueError('Karar ile kanıt uyuşmuyor')
        if asti:
            son.add(tur)
    if gorulen != {(i, ad) for i in range(1, 21) for ad in tavan}:
        raise ValueError('Yirmi tur tamamlanmamış')
    print(f'{len(gorulen)} ölçüm, ilk aşım {len(ilk)}/20 {dict(sayac)}, '
          f'yanlış kırmızı {len(son)}/20 (%{len(son)*5})')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('dizin', type=Path, help='--kalibre veya --tur 20 çıktısının dizini')
    w = p.parse_args().dizin
    if (w / 'olcum.json').exists():
        olcumler(json.loads(oku(w / 'olcum.json')))
    elif (w / 'turlar.jsonl').exists():
        turlar(map(json.loads, oku(w / 'turlar.jsonl').splitlines()))
    else:
        sys.exit('Ölçüm dosyası bulunamadı')
