"""Tek oturumda altı uygulamanın başlığı ve içeriği."""
from hashlib import sha256

from dalga33_pencere_kahin import kare, yazi, IC, ODAK, CUBUK_ARKA
from dalga42_masaustu_kahin import duvar_ornekleri
from masa_olay import tus, fare
from masa_piksel import ILK


def alan(veri, x, y, gen, yuk, adim=1024):
    return b''.join(veri[i:i+gen*3] for i in (3*(adim*r+x) for r in range(y, y+yuk)))


def dogrula(ad, gercek, beklenen):
    # Karmayı günlüğe yaz. Bayt eşitliği de zorunlu kalsın.
    ozet = sha256(gercek).hexdigest()
    hedef = sha256(beklenen).hexdigest()
    assert ozet == hedef and gercek == beklenen, (ad, ozet, hedef)
    print('H6 SHA256', ad, ozet, flush=True)


def yazi_denetle(veri, x, y, ad, renk=IC, olcek=1):
    gen = len(ad)*8
    beklenen = bytearray(renk*gen*16)

    def satir(x, y, n, rgb):
        i = 3*(y*gen+x)
        beklenen[i:i+3*n] = rgb*n
    yazi(satir, 0, 0, ad)
    if olcek == 2:
        beklenen = b''.join(beklenen[i:i+3]*2 for r in range(16) for _ in range(2)
                            for i in range(3*r*gen, 3*(r+1)*gen, 3))
    dogrula((x, y, ad), alan(veri, x, y, gen*olcek, 16*olcek), beklenen)


def resim_denetle(veri, mimari, adim=1024):
    x, y, gen, yuk = {'x86_64': (104, 108, 256, 120), 'aarch64': (120, 100, 544, 304)}[mimari]
    _, _, rgb = duvar_ornekleri()[0]
    beklenen = b''.join(rgb[r*3//yuk][i*4//gen] for r in range(yuk) for i in range(gen))
    dogrula('resim.png', alan(veri, x, y, gen, yuk, adim), beklenen)


def temel(s, oku, ilk, kapanis, rastgele=None):
    # Tarama kodları ve görünen karakterler ayrı kanallardan sınanır.
    kodlar = {'a': 30, 'b': 48, 'c': 46, 'd': 32}
    def yaz(varsayilan):
        metin = ''.join(rastgele.choice('abcd') for _ in varsayilan) if rastgele else varsayilan
        for harf in metin:
            tus(s, kodlar[harf], harf=ord(harf))
        return metin

    assert oku().startswith(ilk)
    ilk_harf = yaz('a')
    satir = kare([ILK], 1, (0, 0), {1: ['> '+ilk_harf]}, gen=1024, yuk=744, denetimler=True, duvar=True)
    dogrula('Terminal 1', oku()[:len(satir)], satir)
    tus(s, 14)
    assert oku().startswith(ilk)
    print('Terminal 1 OK')

    def ac(n, ad):
        tus(s, 59, 4)
        for _ in range(n):
            tus(s, 336)
        tus(s, 28)
        v = oku()
        yazi_denetle(v, 88, 76, ad, ODAK)
        return v

    def kapat(ad):
        tus(s, 62, 4)
        assert oku().startswith(ilk)
        kapanis(ad)

    v = ac(1, 'Dosyalar')
    yazi_denetle(v, 88, 100, 'Diskler', CUBUK_ARKA)
    yazi_denetle(v, 168, 100, '/ram', CUBUK_ARKA)
    print('Dosyalar OK')
    yazi_denetle(v, 168, 132, 'resim.png')
    fare(s, 180, 140)
    # Uzun oturumda ana makinenin zamanlaması iki tık arasını uzatabilir.
    # Liste satırını fareyle seç, süre sınırı olmayan Enter ile aç.
    fare(s, 180, 140, 1)
    fare(s, 180, 140, 0)
    fare(s, 0, 0)
    tus(s, 28)
    v = oku()
    yazi_denetle(v, 104, 84, 'Görüntüleyici', ODAK)
    resim_denetle(v, 'x86_64')
    print('Görüntüleyici PNG OK')
    tus(s, 62, 4)
    kapanis('Görüntüleyici')
    kapat('Dosyalar')
    ac(1, 'Düzenle')
    belge = yaz('ab')
    yazi_denetle(oku(), 88, 100, belge)
    tus(s, 14)
    tus(s, 14)
    print('Düzenle OK')
    tus(s, 62, 4)
    yazi_denetle(oku(), 88, 212, 'Kaydetmeden kapat? E/H', CUBUK_ARKA)
    tus(s, 18, harf=101)
    assert oku().startswith(ilk)
    kapanis('Düzenle')
    v = ac(2, 'Ayarlar')
    yazi_denetle(v, 88, 100, 'Yazı 1x  F2')
    tus(s, 60)
    yazi_denetle(oku(), 88, 100, 'Yazı 2x  F2', olcek=2)
    tus(s, 60)
    yazi_denetle(oku(), 88, 100, 'Yazı 1x  F2')
    print('Ayarlar OK')
    kapat('Ayarlar')
    v = ac(2, 'Görev yöneticisi')
    yazi_denetle(v, 88, 132, 'PID   Durum Dilim  Surec')
    yazi_denetle(v, 240, 148, 'MASAUSTU.ELF')
    tus(s, 60)
    yazi_denetle(oku(), 360, 292, 'Bellek %  10 dk')
    tus(s, 60)
    yazi_denetle(oku(), 360, 292, 'Bellek %  60 sn')
    print('Görev yöneticisi OK')
    kapat('Görev')

    # İlk terminal oturum tanığıdır. Menüde iki adım daha ile başa dön.
    tus(s, 59, 4)
    tus(s, 336)
    tus(s, 336)
    tus(s, 28)
    son_harf = yaz('a')
    yazi_denetle(oku(), 88, 100, '> '+son_harf)
    kapat('Terminal')
