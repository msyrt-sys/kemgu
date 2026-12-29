"""x86 GOP ve ARM RAMFB için ortak bölge ölçütü."""
from hashlib import sha256
import re


def bolgeler(gen, yuk, pencere):
    yield 'duvar', gen-96, 16, 80, 48
    yield 'cubuk', 0, yuk-24, 80, 24
    if pencere:
        _, x, y, *boyut = pencere
        g, h = boyut or (272, 160)
        yield 'baslik', x, y, min(160, g), 24
        yield 'icerik', x, y+24, min(160, g), min(32, h-24)


def ozetler(veri, gen, yuk, pencere, *, liste=False):
    assert len(veri) == gen*yuk*3
    sonuc = []
    for ad, x, y, g, h in bolgeler(gen, yuk, pencere):
        if liste and ad == 'icerik':
            ad, y, h = 'liste', pencere[2]+60, 16
        assert 0 <= x <= gen-g and 0 <= y <= yuk-h
        ozet = sha256()
        for r in range(y, y+h):
            i = 3*(gen*r+x)
            ozet.update(veri[i:i+g*3])
        sonuc.append(f'EKRAN OZET {ad} {x} {y} {g} {h} {ozet.hexdigest()}'.encode())
    return sonuc


def arm_hazir(c, *, cubuk=True):
    veri = c.bekle(b'MASAUSTU OZET SON\n')
    satirlar = veri.splitlines()
    if not cubuk:
        assert satirlar[0] == b'baslat masaustu' and satirlar[1].startswith(b'MASAUSTU HAZIR')
    hazir, = [s for s in satirlar if s.startswith(b'MASAUSTU HAZIR')]
    assert re.fullmatch(rb'MASAUSTU HAZIR [0-9]+x[0-9]+', hazir), hazir
    adlar = [b'duvar', b'cubuk'] if cubuk else [b'duvar']
    alanlar = satirlar[satirlar.index(hazir)+1:-1]
    for satir in alanlar:
        assert re.fullmatch(rb'EKRAN OZET [a-z]+(?: [0-9]+){4} [0-9a-f]{64}', satir), satir
    assert [s.split()[2] for s in alanlar] in (adlar, adlar+[b'baslik', b'icerik'])
    return hazir, alanlar
