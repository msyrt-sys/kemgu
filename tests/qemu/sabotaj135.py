"""Sağlam GOP karesinden tek değişkenli olumsuz denetimler üret."""
from denetim135 import denetle


def boz(im, ad, alan, oran):
    g, h = im.size
    n = 0

    def dene(kod, kutu=None, renk='#000000', indis=None, deger=None):
        nonlocal n
        veri = list(alan)
        kare = im.copy()
        if kutu:
            kare.paste(renk, tuple(i*oran for i in kutu))
        if indis is not None:
            veri[indis] = deger
        sorun, _ = denetle(kare, ad, veri, oran)
        assert kod in sorun, (ad, kod, sorun)
        n += 1

    if ad == 'masa':
        sat = (h//oran-16)//16*16
        x = (g//oran-168)//8*8
        dene('simge-örtüşme', (64, 48, 80, 64), '#102032')
        dene('menü-düğmesi', (16, sat, 32, sat+16))
        dene('klavye', (x, sat, x+32, sat+16))
        dene('göstergeler', (x-200, sat, x-168, sat+16))
        dene('saat', (x+104, sat, x+112, sat+16))
    if ad in ('dosyalar', 'terminal', 'hata', 'resim'):
        x, y, w, b, sut, satir, _ = alan
        sx, sy = x+8, y+64
        if ad == 'dosyalar':
            dene('12-dosya', (sx+160, sy+192, sx+248, sy+208))
            dene('kısayol', (sx+8, y+40, sx+88, y+56))
            dene('başlık', (sx, y+8, sx+8, y+24))
            dene('araç', (sx, y+40, sx+16, y+56))
            # Gerçek glif maskesi kalsın, yalnız arka plan parlaklığı değişsin.
            sol, ust = sx*oran, (y+8)*oran
            kare = im.copy()
            for i in range(sol, sol+64*oran):
                for j in range(ust, ust+16*oran):
                    if kare.getpixel((i, j)) == (42, 96, 153):
                        kare.putpixel((i, j), (175, 185, 195))
            sorun, _ = denetle(kare, ad, alan, oran)
            assert 'kontrast' in sorun and 'başlık' not in sorun, sorun
            n += 1
        if ad == 'terminal':
            dene('durum', (sx, y+b-24, sx+16, y+b-8))
            sat = (h//oran-16)//16*16
            dene('görev-düğmesi', (80, sat, 96, sat+16))
            dene('boyut', indis=2, deger=320)
            dene('80×24', indis=4, deger=79)
            dene('sınır', indis=1, deger=h//oran-b)
            dene('iç-boşluk', indis=2, deger=8+8*sut)
            dene('içerik-taşma', indis=5, deger=satir+4)
            dene('kelime', (sx+32*8, sy, sx+38*8, y+b-24), '#17283b')
        if ad == 'hata':
            sol, ust = x+(w-384)//2, y+(b-148)//2
            dene('hata', (sol+16, ust+36, sol+56, ust+52))
        if ad == 'resim':
            dene('fotoğraf', (sx, sy, x+w-8, y+b-32))
    return n
