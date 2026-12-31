"""Olay hazırlığı bittikten sonraki işaretten bir sonraki beklemeye kadar."""
from collections import defaultdict
from statistics import median
from struct import iter_unpack


def olaylar(i):
    yield from ('belge_ac', 'harf', 'kaydet', 'belge_kapat', 'web_ac', 'sayfa', 'web_kapat', 'terminal_ac')
    for j in range(10):
        yield from ('p' if j%2 == 0 else 'e', 'yapistir', 'komut')
    if i%2 == 0:
        yield from ('indir_yapistir', 'indir')
    yield 'terminal_kapat'


def denetle(an, olay):
    assert len(an) == 2*len(olay), ('işaret', len(an), len(olay))
    assert all(x < y and a < b for (x, a), (y, b) in zip(an, an[1:])), 'saat/komut sırası'


def rapor(veri):
    an = list(iter_unpack('=QQ', veri))
    olay = [(i, ad) for i in range(102) for ad in olaylar(i)]
    denetle(an, olay)
    # Eksik işaret, durmuş saat ve ilerlemeyen komut sayacı.
    for eksik in (an[:-1], [(an[1][0], an[0][1]), *an[1:]], [(an[0][0], an[1][1]), *an[1:]]):
        try:
            denetle(eksik, olay)
        except AssertionError:
            continue
        raise AssertionError('Bozuk ölçüm kabul edildi')
    print('SAAT284 OK', len(an), 'işaret, 3 bozma')
    sure = defaultdict(list)
    komut = defaultdict(list)
    for (i, ad), (x, a), (y, b) in zip(olay, an[::2], an[1::2], strict=True):
        if i < 2:
            continue
        sure[ad].append((y-x)/1000)
        komut[ad].append(b-a)
    for ad in sorted(sure, key=lambda k: -sum(komut[k])):
        print('HIZ284', ad, len(sure[ad]), sum(komut[ad]), median(komut[ad]), round(min(sure[ad]), 2))
    for ad in ('p', 'e'):
        # Sekiz saatlik iş gününün ilk ve son sekizde biri.
        assert len(sure[ad]) == 500
        for saat, dilim in [('ilk', slice(0, 62)), ('son', slice(-62, None))]:
            d = sorted(sure[ad][dilim])
            print('TUS284', ad, saat, 'µs', d[0], median(d), d[58], 'komut', median(komut[ad][dilim]))
