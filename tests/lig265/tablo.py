"""Ölçüm kayıtlarını lig217 kâhinine ve karşılıklı profillere bağla."""
import csv
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'lig217'))
from lig import ISLER, KOK
from olc import OLCU, baslik, oran

BELGE = KOK.parents[1] / 'docs/drivers'


def oku(ad, isler):
    with (BELGE / ('codex' + ad + '.tsv')).open(encoding='utf-8', newline='') as f:
        veri = list(csv.DictReader(f, delimiter='\t'))
    anahtar = [(r['iş'], int(r['boy'])) for r in veri]
    if anahtar != [(ad, b) for ad in isler for b in range(3)]:
        raise ValueError((ad, 'iş veya boy eksik'))
    return dict(zip(anahtar, veri, strict=True))


def satir(r, kollar, ilk):
    if list(r) != baslik(kollar) or (r['n'], r['karma']) != (ilk['n'], ilk['karma']):
        raise ValueError('Başlık veya çıktı')
    for k in kollar[1:]:
        for olcu in OLCU:
            x, y = int(r['K_'+olcu]), int(r[k+'_'+olcu])
            if min(x, y) <= 0 or oran(x, y) != r['K/'+k+'_'+olcu]:
                raise ValueError((r['iş'], k, olcu))


def denetle_tablo():
    ilk = oku('217_lig', ISLER)
    once = oku('265_taban', ISLER)
    son = oku('265_lig', ISLER)
    for tablo, ad, kollar in [(once, 'profil', ['K', 'C', 'CPP', 'N']),
                              (son, 'son_profil', ['K', 'T', 'C'])]:
        profil = oku('265_'+ad, ISLER)
        for anahtar, r in tablo.items():
            satir(r, kollar, ilk[anahtar])
            for k in ('K', 'C'):
                toplam = sum(int(profil[anahtar][k+'_'+s]) for s in
                             ('çağrı', 'koşullu', 'karşılaştırma', 'bellek', 'diğer'))
                if toplam != int(r[k+'_komut']):
                    raise ValueError((anahtar, k, toplam))
    for anahtar, r in son.items():
        if once[anahtar]['K_komut'] != r['T_komut'] or once[anahtar]['C_komut'] != r['C_komut']:
            raise ValueError((anahtar, 'taban farkı'))
    for ad, kollar in [('tur2', ['K', 'C', 'U2', 'U4']), ('tur3', ['K', 'C', 'A', 'B'])]:
        for anahtar, r in oku('265_'+ad, ['seyrek', 'fft', 'sudoku', 'fark']).items():
            satir(r, kollar, ilk[anahtar])
            if r['K_komut'] != son[anahtar]['K_komut']:
                raise ValueError((anahtar, ad))
    anahtar = ('fark', 2)
    try:
        satir(dict(son[anahtar], T_ns='0'), ['K', 'T', 'C'], ilk[anahtar])
    except ValueError:
        print('KIRMIZI geçersiz taban süresi')
    else:
        raise ValueError('Tablo bozması kaçtı')
    print('Lig265 tablo ve profil 2 × 102, ek havuz 2 × 12')


if __name__ == '__main__':
    denetle_tablo()
