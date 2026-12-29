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


def duvar(im, resim=None, secili=None):
    if resim:
        satirlar = [b''.join(s[len(s)*x//im.width] for x in range(im.width)) for s in resim]
        im.frombytes(b''.join(satirlar[len(resim)*y//im.height] for y in range(im.height)))
    else:
        for y in range(0, im.height, r.SERIT):
            kutu(im, 0, y, im.width, r.SERIT, r.duvar_rengi(y))
    for y, ad, ic, kenar in [(16, 'Terminal', r.IC, r.PNC_ODAK), (88, 'Merhaba', r.ON, 0x69859e)]:
        if secili == ad:
            kutu(im, 12, y-4, 72, 56, r.CIZGI)
            kutu(im, 13, y-3, 70, 54, r.SECIM)
        kutu(im, 32, y, 28, 28, kenar)
        kutu(im, 33, y+1, 26, 26, ic)
        yaz(im, 16, y+32, ad, r.BEYAZ if secili == ad else r.ON)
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


def terminal(im, p, odak, girdi, gecmis=()):
    if len(p) != 5:
        raise ValueError(f"Pencere beş alan gerektirir (no, x, y, en, boy), gelen {len(p)}")
    no, x, y, w, h = p
    cerceve(im, p, f'Terminal {no}', no == odak)
    araclar(im, p, [('Kopyala', 'Ctrl+C'), ('Yapıştır', 'Ctrl+V'), ('Geçmiş', 'PgUp')])
    for i, satir in enumerate(gecmis):
        yaz(im, x+8, y+64+16*i, satir)
    sat = y+64+16*len(gecmis)
    yaz(im, x+8, sat, '> '+girdi)
    kutu(im, x+24+len(girdi)*8, sat, 8, 16, r.ON)
    yaz(im, x+w-120, sat, 'Enter: komut', r.IPUCU)
    kutu(im, x+24, sat, w-32, 1, r.CIZGI)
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


def model(gen, yuk, pencereler=None, odak=1, fare=(0, 0), girdi='', menu_acik=False, *, gecmis=()):
    if (gen, yuk) == (1920, 1080):
        govde = model(960, 528, pencereler, odak, fare, girdi, menu_acik, gecmis=gecmis)
        return fiziksel(Image.frombytes('RGB', (960, 528), govde), gen, yuk).tobytes()
    im = Image.new('RGB', (gen, yuk))
    duvar(im)
    for p in (r.pencere(gen, yuk),) if pencereler is None else pencereler:
        etkin = bool(p) and p[0] == odak
        terminal(im, p, odak, girdi if etkin else '', gecmis if etkin else ())
    cubuk(im)
    x, y = fare
    kutu(im, x-3, y, 7, 1, r.BEYAZ)
    kutu(im, x, y-3, 1, 7, r.BEYAZ)
    if menu_acik:
        menu(im)
    return im.tobytes()


KURULU = ('Terminal', 'Dosyalar', 'Düzenle', 'Görüntüleyici', 'Ayarlar', 'Hesap makinesi',
          'Görev yöneticisi', 'Metin tarayıcı', 'Okuyucu', 'Resim galerisi', 'Dosya arama',
          'Masaüstünden çık')


def menu(im, adlar=KURULU, secim=0):
    y = im.height-24-8-6-26*len(adlar)
    for i, ad in enumerate(adlar):
        son = i == len(adlar)-1
        if son:
            kutu(im, 8, y, 200, 6, r.BOLME)
            kutu(im, 8, y, 200, 1, r.CIZGI)
            y += 6
        kutu(im, 8, y, 200, 26, r.SECIM if i == secim else r.BOLME)
        yaz(im, 20, y+5, ad, 0xf98d8d if son and i != secim else r.BEYAZ)
        y += 26


def fiziksel(im, gen, yuk):
    """İki kat ölçeklemede tam hücreye sığmayan alt şerit temiz kalır."""
    if im.size == (gen, yuk):
        return im
    assert (gen, yuk) == (1920, 1080) and im.size == (960, 528)
    sonuc = Image.new('RGB', (gen, yuk), rgb(r.DUVAR))
    sonuc.paste(im.resize((gen, 2*im.height), Image.Resampling.NEAREST))
    return sonuc


ARACLAR = {
    'Dosyalar': [('Yardım', ''), ('Aç', ''), ('Kopyala', ''), ('Yapıştır', '')],
    'Düzenle': [('Kaydet', 'Ctrl+S'), ('Bul', 'Ctrl+F'), ('Geri al', 'Ctrl+Z')],
    'Görüntüleyici': [('Yaklaştır', '+'), ('Sığdır', '0'), ('Önceki', 'Sol'), ('Sonraki', 'Sağ')],
    'Ayarlar': [('Ağ', 'F1'), ('Tema', 'F3'), ('Arayüz', 'F10'), ('Seç', 'Enter')],
    'Görev yöneticisi': [('Süre', 'F2'), ('Çekirdek', 'F3'), ('Sonlandır', 'Del')],
}
PID = 'PID   Durum  Dilim Surec'


def uygulama(im, p, ad, etkin=True):
    if ad.startswith('Terminal'):
        terminal(im, p, p[0] if etkin else -1, '')
        return
    _, x, y, _, _ = p
    cerceve(im, p, ad, etkin)
    araclar(im, p, ARACLAR[ad])
    if ad == 'Görev yöneticisi':
        yaz(im, x+8, y+96, PID)
        kutu(im, x+8, y+111, len(PID)*8, 1, r.CIZGI)


def sahne(boy, p, ad, *, sagda=False, imlec=True):
    """Seri özetlerin altındaki katmanları da gerçek çizim sırasıyla kur."""
    gen, yuk = boy
    im = Image.new('RGB', boy)
    duvar(im)
    if sagda:
        terminal(im, (2, gen//2, 0, gen//2, yuk-24), 1, '')
    if p[0] > 1:
        terminal(im, r.pencere(gen, yuk), p[0], '')
    if p[0] > 2:
        uygulama(im, r.pencere(gen, yuk, 2), 'Dosyalar', False)
    uygulama(im, p, ad)
    cubuk(im)
    if imlec:
        kutu(im, 0, 0, 4, 1, r.BEYAZ)
        kutu(im, 0, 0, 1, 4, r.BEYAZ)
    return im
