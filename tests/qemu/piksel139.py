"""1280×800 masaüstünde PSF hücreleri ve piksel şeritleri."""
from hashlib import sha256

from bekle import EkranIzi, bekle
from psf_kahin import screendump


def eslesme(c, x, y, gen, boy, rgb, ad, satir=1):
    """Beklenen renkleri konuk çiziminden bağımsız üret, yalnız ilgili alanı karşılaştır."""
    assert len(rgb) == gen*boy*3
    hedef = sha256(rgb).digest()
    iz = EkranIzi(c.p, rgb, gen*3)

    def oku():
        g, h, veri = screendump(c.q.f, c.w/'alan127.ppm', c.q.response)
        assert (g, h) == (1280, 800)
        for j in range(y, y+16*satir, 16):
            ekran = b''.join(veri[3*(g*i+x):3*(g*i+x+gen)] for i in range(j, j+boy))
            if sha256(ekran).digest() == hedef:
                return j, hedef.hex()
            iz.gozle(ekran)
        return None
    return bekle(f'{ad} ({x},{y})', oku, sure=12, surec=c.p, ilerleme=iz)


def istem(c, metin, x=104, y=128):
    """Komut satırının ilk iki hücresinden sonra üst ayraç glifleri de örter."""
    from gorunum139 import IC, CIZGI
    from kosucu.masa120 import ciz
    rgb = bytearray(ciz('> '+metin, IC))
    rgb[48:48+24*len(metin)] = CIZGI.to_bytes(3, 'big')*(8*len(metin))
    return eslesme(c, x, y, 16+8*len(metin), 16, rgb, '> '+metin)
