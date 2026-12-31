"""Sabit GOP hücreleri ve sınama araçlarının kısa sözleşme denetimi."""
import ast
from collections import Counter
import csv
import inspect
from pathlib import Path
import sys

sys.path[:0] = ['tests/qemu', 'tools/kural']
import gorunum139 as r
from isaretle import alan_yeri, maskele
from masa_model139 import model
from seri_akis import SeriAkis

TABLO = Path('docs/drivers/codex164_konumlar.tsv')


def oku(yol):
    return yol.read_text(encoding='utf-8')


def hucreler(yol, metin):
    """Yalnız sözdizimini oku. Konuk betiklerini içe aktarma."""
    if 'hucre' not in metin and 'SeriKabuk' not in metin:
        return
    agac = ast.parse(metin, str(yol))
    adlar = {a.asname or a.name: a.name for a in ast.walk(agac) if isinstance(a, ast.alias)}
    for n in ast.walk(agac):
        if not isinstance(n, ast.Call):
            continue
        ad = getattr(n.func, 'attr', getattr(n.func, 'id', ''))
        if isinstance(n.func, ast.Name):
            ad = adlar.get(ad, ad)
        if ad == 'SeriKabuk':
            # dalga41_uzun_qemu.SeriKabuk kurucuyu SeriAkis'tan devralır.
            try:
                inspect.signature(SeriAkis).bind(*n.args, **{a.arg: a.value for a in n.keywords})
            except TypeError as hata:
                raise ValueError(f'{yol}:{n.lineno} SeriKabuk kurucu argümanı hatalı, {hata}') from hata
        # masa100 yeniden dışa aktarır. Modelin hucre(no, sütun, satır) çağrısıyla karıştırma.
        kisa = ad == 'hucre' and n.args and getattr(n.args[0], 'id', '') == 'c'
        if ad != 'uygulama_hucre' and not kisa:
            continue
        args = list(n.args)
        if len(args) > 1 and isinstance(args[1], ast.Starred):
            if not isinstance(args[1].value, (ast.List, ast.Tuple)):
                continue
            args[1:2] = args[1].value.elts
        alan = dict(zip(('c', 'x', 'y', 'metin'), args))
        alan.update((k.arg, k.value) for k in n.keywords)
        x, y = (getattr(alan.get(a), 'value', None) for a in ('x', 'y'))
        if isinstance(x, int) and isinstance(y, int):
            yield (Path(yol).as_posix(), x, y), n.lineno


def istisnalar():
    say = Counter()
    with TABLO.open(encoding='utf-8', newline='') as f:
        for satir in csv.DictReader(f, delimiter='\t'):
            anahtar = satir['yol'], int(satir['x']), int(satir['y'])
            if anahtar in say or not satir['gerekçe'].strip() or int(satir['adet']) < 1:
                raise ValueError(f'Geçersiz konum kaydı {anahtar}')
            say[anahtar] = int(satir['adet'])
    return say


def denetle(kayitlar, izin):
    for anahtar, satir in kayitlar:
        yol, x, y = anahtar
        if not izin[anahtar]:
            raise ValueError(f'{yol}:{satir} modelle çelişen sabit konum ({x}, {y}), '
                             f'gorunum139 kullanın. İlk istem {r.hucre()}, başlık {r.baslik()}')
        izin[anahtar] -= 1
    if +izin:
        raise ValueError(f'Kullanılmayan konum kaydı {+izin}')


def bozma():
    def reddet(ileti, dene):
        try:
            dene()
        except ValueError as hata:
            if ileti not in str(hata):
                raise
            print('Beklenen ret', hata)
        else:
            raise AssertionError(f'Bozma kaçtı, beklenen ileti {ileti}')

    def dene(kod):
        denetle(hucreler('bozma.py', kod), Counter())

    reddet('modelle çelişen sabit konum', lambda: dene("uygulama_hucre(c, 72, 92, '> ')"))
    reddet('Pencere beş alan gerektirir', lambda: model(1280, 800, [(1, 64, 64)]))
    reddet('SeriKabuk kurucu argümanı', lambda: dene('SeriKabuk(p)'))
    alan = 'hata_say: tam32;'
    ilk = f'yapı Diger {{ {alan} }} // yapı Ayr {{ {alan} }}\n'
    for adet in (0, 2):
        kaynak = ilk + 'yapı Ayr { ' + (alan+' ')*adet + '}'
        reddet(f'tek işaretleme noktası bekleniyor, bulunan {adet}',
               lambda: alan_yeri(maskele(kaynak), 'Ayr', alan))
    kaynak = ilk + 'yapı Ayr { ' + alan + ' }'
    if alan_yeri(maskele(kaynak), 'Ayr', alan) != kaynak.rindex(alan):
        raise AssertionError('Adaş alana işaret kondu')


def main():
    izin = istisnalar()
    adet = sum(izin.values())
    denetle((k for p in sorted(Path('tests').rglob('*.py')) for k in hucreler(p, oku(p))), izin)
    bozma()
    print(f'Yerleşim164 geçti, {adet} gerekçeli sabit hücre')


if __name__ == '__main__':
    main()
