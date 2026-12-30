"""Bir seferde yalnız bir iddiayı boz. Başka hatayla düşen sınama geçmez."""
from collections import Counter

say = Counter()


def reddet(neden, denetle, *args):
    try:
        denetle(*args)
    except AssertionError as hata:
        assert hata.args and hata.args[0][0] == neden, hata
        say[neden] += 1
        return
    raise AssertionError(('sessiz bozma', neden))


def evre_boz(r, denetle):
    denetle(r)
    for i, neden in [(2, 'evre'), (3, 'evre'), (4, 'evre'), (5, 'evre'), (6, 'evre'),
                     (7, 'yazmaç'), (8, 'zil'), (10, 'süre')]:
        b = list(r)
        b[i] = -1
        reddet(neden, denetle, b)
