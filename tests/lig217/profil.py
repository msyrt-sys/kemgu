"""Üç giriş boyunda çalışan komutların dağılımı ve ilk sekiz sıcak komut."""
from pathlib import Path
import sys

from lig import ISLER, oku


def alan(s):
    op = s.split()[0]
    if op in ('bl', 'blr'):
        return 'çağrı'
    if op.startswith(('b.', 'cb', 'tb')):
        return 'koşullu'
    if op in ('cmp', 'ccmp', 'cmn', 'tst'):
        return 'karşılaştırma'
    if op.startswith(('ld', 'st')):
        return 'bellek'
    return 'diğer'


def ozet(d, ad, b, kol):
    profil = []
    say = dict.fromkeys(['çağrı', 'koşullu', 'karşılaştırma', 'bellek', 'diğer'], 0)
    for satir in oku(d/f'{ad}{b}.{kol}.txt').splitlines():
        v, s = satir.split('\t')
        say[alan(s)] += int(v)
        profil.append(v+' × '+s)
    return [*say.values(), ' · '.join(profil[:8])]


if __name__ == '__main__':
    d = Path(sys.argv[1])
    print('iş', 'boy', *(k+'_'+a for k in ('K', 'C') for a in
          ('çağrı', 'koşullu', 'karşılaştırma', 'bellek', 'diğer', 'sıcak')), sep='\t')
    for ad in ISLER:
        for b in range(3):
            print(ad, b, *ozet(d, ad, b, 'K'), *ozet(d, ad, b, 'C'), sep='\t')
