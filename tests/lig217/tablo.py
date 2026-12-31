"""Kaydedilen süre, sayaç, oran ve sıcak komut dağılımını çapraz denetle."""
import csv
from lig import ISLER, KOK, KOLLAR
from olc import baslik, oran

BELGE = KOK.parents[1]/'docs/drivers'
EK = 'canta satranc topo lz4 sobel lru bagac kara oncelik olay kume arama lu ses seyrek fark fft'.split()
DENEY = {
    'lig': KOLLAR,
    'tur2': 'K R RG RGZ D DA SD STB SGTB'.split(),
    'tur3': 'K P C'.split(),
    'tekrar': 'K R W S Y STY STYB Z C CPP N'.split(),
    'cikis': 'K C J S JS JST JSB JSTB'.split(),
    'ir': 'K S G H T A U I F SGHTAUIF'.split(),
    'ince': 'K R W D E M B ST SG SA STA'.split(),
    'ek': 'K Y SY STY STYB V Z VZ SGVZ'.split(),
}


def oku_tablo(ad, isler=ISLER):
    with (BELGE/f'codex217_{ad}.tsv').open(encoding='utf-8', newline='') as f:
        satirlar = list(csv.DictReader(f, delimiter='\t'))
    if [(r['iş'], int(r['boy'])) for r in satirlar] != [(ad, b) for ad in isler for b in range(3)]:
        raise ValueError((ad, 'Eksik veya sırasız satır'))
    return {(r['iş'], int(r['boy'])): r for r in satirlar}


def denetle(ad, kollar, satir, taban):
    if list(satir) != baslik(kollar):
        raise ValueError((ad, 'Başlık'))
    for alan in ('n', 'karma', 'K_komut'):
        if satir[alan] != taban[alan]:
            raise ValueError((ad, alan))
    for kol in kollar[1:]:
        for a in ('ns', 'KiB', 'komut'):
            x, y = int(satir['K_'+a]), int(satir[kol+'_'+a])
            if min(x, y) <= 0 or oran(x, y) != satir['K/'+kol+'_'+a]:
                raise ValueError((ad, kol, a))


def kontrol():
    taban = oku_tablo('lig')
    for ad, kollar in DENEY.items():
        isler = EK if ad == 'ek' else ISLER
        if ad == 'tekrar':
            isler = 'bagac satranc canta lru sobel topo lz4 oncelik kume arama'.split()
        if ad == 'cikis':
            isler = ['bagac', 'satranc']
        if ad in ('tur2', 'tur3'):
            isler = ['seyrek', 'fark', 'fft']
        for anahtar, satir in oku_tablo(ad, isler).items():
            denetle(ad, kollar, satir, taban[anahtar])
    for anahtar, satir in oku_tablo('profil').items():
        for k in ('K', 'C'):
            toplam = sum(int(satir[k+'_'+a]) for a in ('çağrı', 'koşullu', 'karşılaştırma', 'bellek', 'diğer'))
            if toplam != int(taban[anahtar][k+'_komut']):
                raise ValueError((anahtar, k, toplam))
    return taban


if __name__ == '__main__':
    print('TABLO OK', len(kontrol()))
