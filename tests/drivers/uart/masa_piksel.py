"""KEMGU çizicisinden bağımsız PSF, pencere ve RGB bölge hesabı."""
from hashlib import sha256

from dalga33_pencere_kahin import kare
from dalga42_masaustu_kahin import cubuk_goruntu


def bolgeler(gen, yuk, pencere):
    yield 'duvar', gen-96, 16, 80, 48
    yield 'cubuk', 0, yuk-24, 80, 24
    if pencere:
        _, x, y, *boyut = pencere
        g, h = boyut or (272, 160)
        yield 'baslik', x, y, min(160, g), 24
        yield 'icerik', x, y+24, min(160, g), min(32, h-24)


def ozetler(veri, gen, yuk, pencere):
    assert len(veri) == gen*yuk*3
    sonuc = []
    for ad, x, y, g, h in bolgeler(gen, yuk, pencere):
        assert 0 <= x <= gen-g and 0 <= y <= yuk-h
        ozet = sha256()
        for r in range(y, y+h):
            i = 3*(gen*r+x)
            ozet.update(veri[i:i+g*3])
        sonuc.append(f'EKRAN OZET {ad} {x} {y} {g} {h} {ozet.hexdigest()}'.encode())
    return sonuc


ILK = (1, 64, 64)


def ilk_cubuk(gen, yuk):
    veri = bytearray(cubuk_goruntu(gen, 1, 1, (), 0, False, '00:00:00', duvar=True))
    # Metin hücreleri ekranın başından itibaren 16 satıra hizalıdır.
    # 600 yükseklikte yazı çubuğun ilk satırından, 480 ve 768'de +8'den başlar.
    bas = ((yuk-16)//16)*16-(yuk-24)
    if bas != 8:
        for x, n in ((8, len(' KEMGU')*8), (80, len('Terminal 1')*8)):
            for r in range(24):
                i = (r*gen+x)*3
                j = ((8+r-bas)*gen+x)*3
                if bas <= r < bas+16:
                    veri[i:i+3*n] = veri[j:j+3*n]
                else:
                    veri[i:i+3*n] = veri[(r*gen+x+n)*3:(r*gen+x+n+1)*3]*n
    return bytes(veri)


def model(gen, yuk, pencereler=(ILK,), odak=1, fare=(0, 0)):
    govde = kare(pencereler, odak, fare, {p[0]: ['> '] for p in pencereler},
                 gen=gen, yuk=yuk-24, denetimler=True, duvar=True)
    cubuk = ilk_cubuk(gen, yuk)
    return govde+cubuk


def karsilastir(satirlar, ekran, beklenen, gen, yuk, pencere=ILK):
    gercek = ozetler(ekran, gen, yuk, pencere)
    uretilen = ozetler(beklenen, gen, yuk, pencere)
    assert gercek == uretilen, (gercek, uretilen)
    gelen = [s for s in satirlar.splitlines() if s.startswith(b'EKRAN OZET')]
    assert gelen == gercek, (gelen, gercek)
