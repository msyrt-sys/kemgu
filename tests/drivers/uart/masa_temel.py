"""Tek oturumda altı uygulamanın başlığı ve içeriği."""
from hashlib import sha256

from dalga33_pencere_kahin import yazi, IC, CUBUK_ARKA, rgb
import gorunum139 as r
from dalga42_masaustu_kahin import duvar_ornekleri
from masa_olay import tus, fare
from masa_piksel import model

ODAK = rgb(r.ODAK)


def alan(veri, x, y, gen, yuk, adim=1024):
    return b''.join(veri[i:i+gen*3] for i in (3*(adim*r+x) for r in range(y, y+yuk)))


def dogrula(ad, gercek, beklenen):
    # Karmayı günlüğe yaz. Bayt eşitliği de zorunlu kalsın.
    ozet = sha256(gercek).hexdigest()
    hedef = sha256(beklenen).hexdigest()
    assert ozet == hedef and gercek == beklenen, (ad, ozet, hedef)
    print('H6 SHA256', ad, ozet, flush=True)


def yazi_denetle(veri, x, y, ad, renk=IC, olcek=1, on=r.ON, alt_cizgi=False):
    gen = len(ad)*8
    beklenen = bytearray(renk*gen*16)

    def satir(x, y, n, rgb):
        i = 3*(y*gen+x)
        beklenen[i:i+3*n] = rgb*n
    yazi(satir, 0, 0, ad, on=rgb(on))
    if alt_cizgi:
        satir(0, 15, gen, rgb(r.CIZGI))
    if olcek == 2:
        beklenen = b''.join(beklenen[i:i+3]*2 for r in range(16) for _ in range(2)
                            for i in range(3*r*gen, 3*(r+1)*gen, 3))
    dogrula((x, y, ad), alan(veri, x, y, gen*olcek, 16*olcek), beklenen)


def resim_beklenen(mimari, adim=1024, yukseklik=768):
    x, y, gen, yuk = {'x86_64': r.tuval(adim, yukseklik), 'aarch64': (120, 100, 544, 304)}[mimari]
    _, _, rgb = duvar_ornekleri()[0]
    return (x, y, gen, yuk), b''.join(rgb[r*3//yuk][i*4//gen] for r in range(yuk) for i in range(gen))


def resim_denetle(veri, mimari, adim=1024, yukseklik=768):
    (x, y, gen, yuk), beklenen = resim_beklenen(mimari, adim, yukseklik)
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
    satir = model(1024, 768, girdi=ilk_harf)[:len(ilk)]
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
        yazi_denetle(v, *r.baslik(2), ad, ODAK)
        return v

    def kapat(ad):
        tus(s, 62, 4)
        assert oku().startswith(ilk)
        kapanis(ad)

    v = ac(1, 'Dosyalar')
    yazi_denetle(v, 120, 160, 'Diskler', CUBUK_ARKA)
    yazi_denetle(v, 280, 160, '/ram', CUBUK_ARKA)
    print('Dosyalar OK')
    yazi_denetle(v, 280, 192, 'resim.png')
    fare(s, 292, 200)
    # Uzun oturumda ana makinenin zamanlaması iki tık arasını uzatabilir.
    # Liste satırını fareyle seç, süre sınırı olmayan Enter ile aç.
    fare(s, 292, 200, 1)
    fare(s, 292, 200, 0)
    fare(s, 0, 0)
    tus(s, 28)
    v = oku()
    yazi_denetle(v, *r.baslik(3), 'Görüntüleyici', ODAK)
    resim_denetle(v, 'x86_64')
    print('Görüntüleyici PNG OK')
    tus(s, 62, 4)
    kapanis('Görüntüleyici')
    kapat('Dosyalar')
    ac(1, 'Düzenle')
    belge = yaz('ab')
    yazi_denetle(oku(), 176, 160, belge)
    tus(s, 14)
    tus(s, 14)
    print('Düzenle OK')
    tus(s, 62, 4)
    yazi_denetle(oku(), *r.kutu(1024, 768), 'Kaydetmeden kapat? E/H', rgb(r.BOLME), on=r.BEYAZ)
    tus(s, 18, harf=101)
    assert oku().startswith(ilk)
    kapanis('Düzenle')
    v = ac(2, 'Ayarlar')
    yazi_denetle(v, 360, 164, '1x  F2', rgb(r.SECIM), on=r.BEYAZ)
    tus(s, 60)
    yazi_denetle(oku(), 440, 168, '2x  F2', rgb(r.SECIM), olcek=2, on=r.BEYAZ)
    tus(s, 60)
    yazi_denetle(oku(), 360, 164, '1x  F2', rgb(r.SECIM), on=r.BEYAZ)
    print('Ayarlar OK')
    kapat('Ayarlar')
    v = ac(2, 'Görev yöneticisi')
    yazi_denetle(v, 120, 192, 'PID   Durum  Dilim Surec', alt_cizgi=True)
    yazi_denetle(v, 272, 208, 'MASAUSTU.ELF')
    tus(s, 60)
    yazi_denetle(oku(), 448, 352, 'Bellek %  10 dk')
    tus(s, 60)
    yazi_denetle(oku(), 448, 352, 'Bellek %  60 sn')
    print('Görev yöneticisi OK')
    kapat('Görev')

    # İlk terminal oturum tanığıdır. Menüde iki adım daha ile başa dön.
    tus(s, 59, 4)
    tus(s, 336)
    tus(s, 336)
    tus(s, 28)
    son_harf = yaz('a')
    # İstem ayıracı üçüncü hücrenin üst sırasını kaplar.
    v = oku()
    yazi_denetle(v, 120, 160, '> ')
    from masa_model139 import maske
    hedef = b''.join(rgb(r.ON) if bit else IC for bit in maske(son_harf).getdata())
    dogrula(son_harf, alan(v, 136, 160, 8, 16), rgb(r.CIZGI)*8+hedef[24:])
    kapat('Terminal')
