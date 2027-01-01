"""Konuk satırını UART akışından yeniden kur. Kâhin VT'nin kullanılan alt kümesini işler."""
import re
import unicodedata

KACIS = re.compile(r'\x1b\[([0-9]*)([ABCDGKJ])')


def ekran(akis, en):
    hucre = {}
    x = y = i = 0
    while i < len(akis):
        m = KACIS.match(akis, i)
        if m:
            i = m.end()
            n = int(m[1] or 1)
            op = m[2]
            if op == 'K':
                assert n == 2
                hucre = {p: k for p, k in hucre.items() if p[0] != y}
            elif op == 'J':
                assert n == 0
                hucre = {p: k for p, k in hucre.items() if p < (y, x)}
            elif op == 'G':
                assert 1 <= n <= en
                x = n-1
            elif op == 'A':
                y -= n
                assert y >= 0
            elif op == 'B':
                y += n
            elif op == 'C':
                x = min(x+n, en-1)
            elif op == 'D':
                x = max(min(x, en-1)-n, 0)
            continue
        k = akis[i]
        i += 1
        if k == '\r':
            x = 0
        elif k == '\b':
            x = max(min(x, en-1)-1, 0)
        elif unicodedata.combining(k):
            hucre[y, x-1] += k
        else:
            assert k.isprintable(), (k, akis[i:i+30])
            gen = 2 if unicodedata.east_asian_width(k) in 'WF' else 1
            if x+gen > en:
                y += 1
                x = 0
            hucre[y, x] = k
            x += gen
    return {p: k for p, k in hucre.items() if k != ' '}, (y, x)


def dogrula(ad, konu, yanki, en, satir, imlec):
    istem = 'kemgu> ' if ad == 'ARM64' else '> '
    akis = (istem if ad == 'ARM64' else '') + yanki.decode()
    # Enter, imleci komutun son fiziksel satırına getirebilir.
    tasima = re.search(r'\x1b\[([0-9]+)B$', akis)
    if tasima:
        akis = akis[:tasima.start()]
    goruntu, yer = ekran(akis, en)
    hedef, son = ekran(istem+satir, en)
    _, im = ekran(istem+satir[:imlec], en)
    if imlec < len(satir) and im[1] == en:
        im = (im[0]+1, 0)
    assert goruntu == hedef, (ad, konu, 'hücre', set(goruntu.items()) ^ set(hedef.items()))
    assert yer == im, (ad, konu, 'imleç', yer, im)
    assert yer[0]+(int(tasima[1]) if tasima else 0) == son[0], (ad, konu, 'Enter')
