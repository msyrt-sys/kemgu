"""KEMGU çizicisinden bağımsız PSF, pencere ve RGB bölge hesabı."""
from masa_ozet import ozetler
from gorunum139 import pencere as ilk_pencere
from masa_model139 import model

ILK, IKI = (ilk_pencere(1024, 768, i) for i in (1, 2))
TASINDI = (2, 216, 144, *IKI[3:])


def ilk_cubuk(gen, yuk):
    return model(gen, yuk)[-24*gen*3:]


def karsilastir(satirlar, ekran, beklenen, gen, yuk, pencere=None):
    pencere = pencere or ilk_pencere(gen, yuk)
    gercek = ozetler(ekran, gen, yuk, pencere)
    uretilen = ozetler(beklenen, gen, yuk, pencere)
    assert gercek == uretilen, (gercek, uretilen)
    gelen = [s for s in satirlar.splitlines() if s.startswith(b'EKRAN OZET')]
    assert gelen == gercek, (gelen, gercek)
