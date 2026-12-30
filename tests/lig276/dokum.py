"""Lig265 ölçüm dizininden büyük boy dökümü. Sayaçlı kopyalar süreye girmez."""
import csv
from pathlib import Path
import re
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'lig217'))
from lig import bagla, calistir, cevir, oku, yaz
from profil import ozet

DONGU = {
    'kara': 'özyinelemeli ekleme, renk ve döndürme',
    'olay': 'sabit boylu yığında aşağı iniş',
    'bfs': 'kuyruk, dört ardılda dolaylı ziyaret',
    'lcs': 'satır içi bağımlılık, koşullu yazma',
    'canta': 'azalan indis, koşullu en büyük',
    'huffman': 'iki kuyruktan iki kez seçim',
    'adler': 'bağımlı iki işaretli kalan',
    'sanal': 'işlem koduna göre çoklu dal',
    'ifade': 'iç içe rakam ve terim tarama',
    'sozcuk': 'kısa devreli harf ve rakam tarama',
    'markdown': 'karaktere göre değişken uzunluklu yazma',
    'arama': 'önekten geri adım ve eşleşme',
    'fft': 'üç kat, kelebekte ardışık çiftler',
    'seyrek': 'satır sonu yükü ve dolaylı çarpım',
    'karar': 'özellikten çocuğa bağımlı iniş',
    'sudoku': 'özyineleme ve maske geri yazma',
    'satranc': 'iç içe taş, yön ve ışın tarama',
    'carp': 'elde bağımlılığı, işaretli bölüm ve kalan',
}


def dokum(d, tablo):
    with tablo.open(encoding='utf-8', newline='') as f:
        veri = {r['iş']: r for r in csv.DictReader(f, delimiter='\t') if r['boy'] == '2'}
    ir = oku(d/'K.ll')
    for metin in (ir, oku(d/'C.opt.ll')):
        if re.search(r'call .*?@(?:malloc|calloc|realloc|kdl_bolge_|kdl_dizi_ekle)', metin):
            raise ValueError('Ayırma çağrısını incele')
    # İlk sayaç hem normal hem kapılı erişim, ikincisi yalnız öğe eni seçen
    # normal erişim. Üçüncü sayaç ilk kapıdaki en sorusunu ayrı tutar.
    sayilar = {}
    with tempfile.TemporaryDirectory(dir=d) as gecici:
        yol = Path(gecici)
        (yol/'kos.o').write_bytes((d/'kos.o').read_bytes())
        for ad, islem in [('sınır', r'(?:al|yaz)k?\.i(?:32|64)'),
                          ('erişimde_en', r'(?:al|yaz)\.i32'), ('kapıda_en', 'gen')]:
            kod, n = re.subn(r'(^define internal .*?@kdl\.'+islem+r'\(.*\ngiris:\n)',
                             r'\1  call void @say195(i32 1)\n', ir, flags=re.M)
            if not n:
                raise ValueError(ad)
            ll = yol/'say.ll'
            yaz(ll, kod+'\ndeclare void @say195(i32)\n')
            exe = bagla(yol, ad, cevir(yol, ad, ll))
            sayilar[ad] = {}
            for is_adi in DONGU:
                _, karma, _, _, say = calistir(exe, is_adi, 2, dosya=d/(is_adi+'2.bin'))
                if karma != veri[is_adi]['karma']:
                    raise ValueError(is_adi)
                sayilar[ad][is_adi] = say
    print('iş', 'döngü', 'K_ayırma', 'C_ayırma', *sayilar,
          *(k+'_'+a for k in 'KC' for a in ['çağrı', 'koşullu', 'kıyas', 'bellek', 'diğer']), sep='\t')
    for ad, bicim in DONGU.items():
        say = []
        for k in 'KC':
            profil = ozet(d, ad, 2, k)[:-1]
            if sum(profil) != int(veri[ad][k+'_komut']):
                raise ValueError((ad, k))
            say.extend(profil)
        print(ad, bicim, 0, 0, *(s[ad] for s in sayilar.values()), *say, sep='\t')


if __name__ == '__main__':
    dokum(*map(Path, sys.argv[1:]))
