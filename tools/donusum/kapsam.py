"""Satır ve sütun aynı türevde bulunan dönüşümlerdir. Köşegen tekil sıklıktır."""
from collections import Counter
from itertools import product

from uret import ISLEM, KOK, plan

TOHUM = 91
ADET = 26100


def kapsam(ds):
    return Counter(cift for d in ds for cift in product(set(d.adim), repeat=2))


def tablo(ds):
    c = kapsam(ds)
    if min(c[a, b] for a in ISLEM for b in ISLEM) < 50:
        raise ValueError('Her dönüşüm çifti en az 50 örnek ister')
    satir = ['\t'.join(('dönüşüm', *ISLEM))]
    for a in ISLEM:
        satir.append('\t'.join([a] + [str(c[a, b]) for b in ISLEM]))
    return '\n'.join(satir)+'\n'


if __name__ == '__main__':
    yol = KOK / 'docs/drivers/codex91_kapsam.tsv'
    yol.write_text(tablo(plan(TOHUM, ADET)), encoding='utf-8')
