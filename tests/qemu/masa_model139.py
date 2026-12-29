"""Bağımsız PSF modeli. QMP'den renk, konum veya örnek piksel almaz."""
from functools import lru_cache
from PIL import Image

import gorunum139 as r
from dalga33_pencere_kahin import yazi


def rgb(renk):
    return tuple(renk.to_bytes(3, 'big'))


@lru_cache(maxsize=128)
def maske(metin):
    im = Image.new('1', (8*len(metin), 16))
    yazi(lambda x, y, n, renk: im.putpixel((x, y), 1), 0, 0, metin)
    return im


def yaz(im, x, y, metin, on=r.ON):
    im.paste(rgb(on), (x, y, x+len(metin)*8, y+16), maske(metin))


def kutu(im, x, y, en, boy, renk):
    im.paste(rgb(renk), (x, y, x+en, y+boy))


def duvar(im):
    for y in range(0, im.height, 24):
        kutu(im, 0, y, im.width, 24, 0x101e30+257*(y//24))
    for y, ad, ic, kenar in [(16, 'Terminal', r.IC, r.PNC_ODAK), (88, 'Merhaba', r.ON, 0x69859e)]:
        kutu(im, 32, y, 28, 28, kenar)
        kutu(im, 33, y+1, 26, 26, ic)
        yaz(im, 16, y+32, ad)
    for i in range(5):
        for y in (23+i, 31-i):
            kutu(im, 38+i, y, 1, 1, r.ON)
    for y in range(96, 109, 4):
        kutu(im, 38, y, 16, 1, 0x69859e)


def cerceve(im, p, ad, etkin):
    _, x, y, w, h = p
    kutu(im, x, y, w, h, r.KENAR)
    kutu(im, x+1, y+1, w-2, 27, r.ODAK if etkin else r.PASIF)
    kutu(im, x+1, y+28, w-2, h-29, r.IC)
    yaz(im, x+8, y+8, ad)
    if etkin:
        kutu(im, x+w-52, y+3, 51, 22, r.PNC_ODAK)
    kutu(im, x+w-52, y+3, 22, 22, r.ARAC)
    kutu(im, x+w-46, y+17, 10, 2, r.BEYAZ)
    kutu(im, x+w-26, y+3, 22, 22, r.KAPAT)
    for i in range(6, 16):
        for j in (i, 21-i):
            kutu(im, x+w-26+i, y+3+j, 1, 1, r.BEYAZ)
    for n in (8, 13):
        for j in range(2, n-1):
            kutu(im, x+w-n+j, y+h-j, 1, 1, r.KENAR)


def araclar(im, p, tuslar):
    _, x, y, w, _ = p
    sol = x+8
    for ad, kisayol in tuslar:
        en = 16+8*len(ad)+(8+8*len(kisayol) if kisayol else 0)
        if sol+en > x+w-8:
            break
        kutu(im, sol, y+36, en, 24, r.CIZGI)
        kutu(im, sol+1, y+37, en-2, 22, r.ARAC)
        yaz(im, sol+8, y+40, ad, r.BEYAZ)
        if kisayol:
            yaz(im, sol+16+8*len(ad), y+40, kisayol, r.KISAYOL)
        sol += en+6


def terminal(im, p, odak, girdi):
    no, x, y, w, h = p
    cerceve(im, p, f'Terminal {no}', no == odak)
    araclar(im, p, [('Kopyala', 'Ctrl+C'), ('Yapıştır', 'Ctrl+V'), ('Geçmiş', 'PgUp')])
    yaz(im, x+8, y+64, '> '+girdi)
    kutu(im, x+24+len(girdi)*8, y+64, 8, 16, r.ON)
    yaz(im, x+w-120, y+64, 'Enter: komut', r.IPUCU)
    kutu(im, x+24, y+64, w-32, 1, r.CIZGI)
    kutu(im, x+8, y+h-24, w-16, 16, r.ALT)
    yaz(im, x+8, y+h-24, 'Kabuk')


def cubuk(im):
    y = im.height-24
    kutu(im, 0, y, im.width, 24, r.ALT)
    kutu(im, 0, y, im.width, 1, r.KENAR)
    kutu(im, 8, y+4, 60, 20, r.SECIM)
    kutu(im, 80, y+4, 168, 20, r.ODAK)
    sat = (im.height//16-1)*16
    for x, ad, on, arka in [(8, ' KEMGU', r.BEYAZ, r.SECIM), (80, 'Terminal 1', r.ON, r.ODAK)]:
        kutu(im, x, sat, len(ad)*8, 16, arka)
        yaz(im, x, sat, ad, on)


def model(gen, yuk, pencereler=None, odak=1, fare=(0, 0), girdi='', menu_acik=False):
    im = Image.new('RGB', (gen, yuk))
    duvar(im)
    for p in (r.pencere(gen, yuk),) if pencereler is None else pencereler:
        terminal(im, p, odak, girdi if p[0] == odak else '')
    cubuk(im)
    x, y = fare
    kutu(im, x-3, y, 7, 1, r.BEYAZ)
    kutu(im, x, y-3, 1, 7, r.BEYAZ)
    if menu_acik:
        menu(im)
    return im.tobytes()


def menu(im):
    """Kurulu oturumdaki ilk on bir uygulama ve çıkış satırı."""
    adlar = ('Terminal', 'Dosyalar', 'Düzenle', 'Görüntüleyici', 'Ayarlar', 'Hesap makinesi',
             'Görev yöneticisi', 'Metin tarayıcı', 'Okuyucu', 'Resim galerisi', 'Dosya arama')
    y = im.height-24-8-318
    kutu(im, 8, y, 200, 318, r.BOLME)
    kutu(im, 8, y, 200, 26, r.SECIM)
    for i, ad in enumerate(adlar):
        yaz(im, 20, y+5+i*26, ad, r.BEYAZ)
    kutu(im, 8, y+286, 200, 1, r.CIZGI)
    yaz(im, 20, y+297, 'Masaüstünden çık', 0xf98d8d)
