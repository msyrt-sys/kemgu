"""İki donanim rapor --json belgesindeki değişiklikleri tür ve BDF ile göster."""
import argparse
import json
from pathlib import Path
import re

TURLER = ('NVMe', 'AHCI', 'HDA', 'I219')
ALANLAR = ('kimlik', 'bar', 'adres', 'yuksek', 'eslendi_uc', 'durum')


def nesne(ciftler):
    sonuc = dict(ciftler)
    if len(sonuc) != len(ciftler):
        raise ValueError('Yinelenen JSON anahtarı')
    return sonuc


def oku(yol):
    veri = json.loads(yol.read_text(encoding='utf-8-sig'), object_pairs_hook=nesne)
    if (not isinstance(veri, dict) or set(veri) != {'surum', *TURLER}
            or type(veri['surum']) is not int or veri['surum'] != 1):
        raise ValueError(f'{yol} desteklenmeyen rapor')
    kayit = {}
    for tur in TURLER:
        if not isinstance(veri[tur], list):
            raise ValueError(f'{tur} dizisi eksik')
        for v in veri[tur]:
            if (not isinstance(v, dict) or set(v) != {'bdf', *ALANLAR}
                    or any(type(v[a]) is not int for a in ('bdf', 'bar', 'adres'))
                    or not 0 <= v['bdf'] < 65536 or not 0 <= v['adres'] < 2**64
                    or v['bar'] != (5 if tur == 'AHCI' else 0)
                    or not isinstance(v['kimlik'], str) or not isinstance(v['durum'], str)
                    or not re.fullmatch('[0-9a-f]{4}:[0-9a-f]{4}', v['kimlik'])
                    or not v['durum'].isprintable() or not v['durum']
                    or type(v['eslendi_uc']) is not bool or v['yuksek'] is not (v['adres'] >= 2**32)):
                raise ValueError(f'{tur} için geçersiz kayıt')
            anahtar = tur, v['bdf']
            if anahtar in kayit:
                raise ValueError(f'{tur} yinelenen BDF {v["bdf"]}')
            kayit[anahtar] = v
    return kayit


def farklar(eski, yeni):
    for k in sorted(eski.keys() | yeni.keys()):
        ad = f'{k[0]} BDF {k[1]}'
        if k not in eski:
            yield f'+ {ad} {yeni[k]["kimlik"]}'
        elif k not in yeni:
            yield f'- {ad} {eski[k]["kimlik"]}'
        else:
            for alan in ALANLAR:
                a, b = eski[k][alan], yeni[k][alan]
                if a != b:
                    if alan == 'adres':
                        a, b = hex(a), hex(b)
                    yield f'{ad} {alan} {a} → {b}'


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('once', type=Path)
    p.add_argument('sonra', type=Path)
    args = p.parse_args()
    try:
        satirlar = list(farklar(oku(args.once), oku(args.sonra)))
    except (OSError, ValueError) as hata:
        p.error(str(hata))
    print('\n'.join(satirlar) or 'Fark yok')
