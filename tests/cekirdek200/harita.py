"""Aynı modül ve aynı aralıklarla ölçülen önce/sonra serilerini birleştir."""
import argparse
import ast
import csv
from pathlib import Path


def oku(p):
    with p.open(encoding='utf-8', newline='') as f:
        baslik, *satirlar = csv.reader(f, delimiter='\t')
    assert baslik == ['is', 'arm64_kvm_ns', 'linux_ns', 'arm_linux', 'x86_tcg_komut']
    tablo = {ad: satir for ad, *satir in satirlar}
    assert len(tablo) == len(satirlar) == 14
    return tablo


def bol(a, b):
    return f'{float(a)/float(b):.3f}'


def yaz(once, sonra, acilis):
    assert list(once) == list(sonra)
    print('is', 'arm64_once_ns', 'linux_once_ns', 'oran_once', 'x86_once_komut',
          'arm64_sonra_ns', 'linux_sonra_ns', 'oran_sonra', 'x86_sonra_komut',
          'arm_kazanc', 'x86_komut_orani', sep='\t')
    for ad, a in once.items():
        b = sonra[ad]
        # İstem için iki konuğun RAM boyu ve seri damgaları aynı ayrı deneyde.
        if ad != 'istem':
            print(ad, *a, *b, bol(a[0], b[0]), bol(a[3], b[3]), sep='\t')

    olcum = {}
    for s in acilis.read_text(encoding='utf-8').splitlines():
        if s.startswith('ortanca '):
            _, ad, hucre = s.split(' ', 2)
            assert ad not in olcum
            olcum[ad] = ast.literal_eval(hucre)
    arm, linux, pc = (olcum[k] for k in ('arm', 'linux_kvm', 'pc'))
    assert (len(arm), len(linux), len(pc)) == (8, 3, 10)
    # PC'de dört süre, dört komut sayısı ve her iki toplam var.
    for ad, a, l, x in zip(('istem', 'ilk_istemci', 'acilis'), arm[-3:], linux,
                            (pc[6], pc[7], pc[9]), strict=True):
        assert min(a, l, x) > 0
        print(ad, *(['NA']*4), a, l, bol(a, l), x, 'NA', 'NA', sep='\t')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    for ad in ('once', 'sonra', 'acilis'):
        p.add_argument(ad, type=Path)
    args = p.parse_args()
    yaz(oku(args.once), oku(args.sonra), args.acilis)
