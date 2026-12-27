"""Seri kâhin. PSF gliflerinden yalnız örneklenen RGB dikdörtgenlerini üret."""
from functools import lru_cache
from hashlib import sha256

from dalga33_pencere_kahin import yazi, IC, ODAK, KENAR, BASLIK, CUBUK_ARKA
from masa_piksel import ilk_cubuk
from masa_ozet import bolgeler

ILK = (1, 64, 64, 272, 160)
IKI = (2, 80, 72, 272, 160)
RESIM = (3, 96, 80, 272, 160)
AYAR = (2, 80, 72, 560, 448)
GOREV = (2, 80, 72, 560, 360)
KARSIT = {bytes.fromhex(a): bytes.fromhex(b) for a, b in (
    ('72839a', 'ffffff'), ('17283b', '000000'), ('326fb2', '0648b0'),
    ('384c65', '303030'), ('223249', '111111'), ('e6eef5', 'ffffff'))}


@lru_cache(maxsize=128)
def beklenen(gen, yuk, pencere, ad='', metin='', sec=False, karsit=False, imlec=False, sagda=False):
    no, px, py, en, boy = pencere
    baslik = ad or f'Terminal {no}'
    alanlar = list(bolgeler(gen, yuk, pencere))
    if pencere == GOREV:
        alanlar[-1] = ('liste', px, py+60, 160, 16)
    sonuc = []
    for tur, x, y, g, h in alanlar:
        veri = bytearray(g*h*3)

        def boya(sol, sy, n, renk):
            a, b = max(sol, x), min(sol+n, x+g)
            if y <= sy < y+h and a < b:
                i = ((sy-y)*g+a-x)*3
                veri[i:i+3*(b-a)] = renk*(b-a)

        if tur == 'cubuk':
            c = ilk_cubuk(gen, yuk)
            for i in range(h):
                veri[i*g*3:(i+1)*g*3] = c[i*gen*3:(i*gen+g)*3]
        else:
            for sy in range(y, y+h):
                renk = bytes((16, 30+sy//24, 48+sy//24)) if not karsit else bytes(3)
                boya(x, sy, g, renk)
                if tur == 'duvar' and sagda:
                    boya(x, sy, g, BASLIK if sy < 24 else IC)
                    if sy < 20:
                        boya(gen-40, sy, 16, KENAR)
                        boya(gen-20, sy, 16, bytes.fromhex('ba4c58'))
                dy = sy-py
                if not 0 <= dy < boy:
                    continue
                boya(px, sy, en, KENAR)
                if 0 < dy < boy-1:
                    boya(px+1, sy, en-2, ODAK if dy < 24 else IC)
                # Sağ yarıya döşenince duvar örneğine pencere düğmeleri de girer.
                if 4 <= dy < 20:
                    boya(px+en-40, sy, 16, KENAR)
                    boya(px+en-20, sy, 16, bytes.fromhex('ba4c58'))
                if 28 <= dy < 60:
                    if ad == 'Dosyalar':
                        boya(px+8, sy, 256 if dy < 44 else 80, CUBUK_ARKA)
                        if sec and dy >= 44:
                            boya(px+88, sy, 176, ODAK)
                    if ad == 'Düzenle' and dy < 44:
                        boya(px+8+len(metin)*8, sy, 8, ODAK)
                    if pencere == RESIM:
                        for i, rgb in enumerate(('2050c0', 'f0b820', 'a04050', '40c080')):
                            boya(px+8+i*64, sy, 64, bytes.fromhex(rgb))
            if tur == 'baslik':
                yazi(boya, px+8, py+4, baslik)
            elif tur == 'liste':
                yazi(boya, px+8, py+60, 'PID   Durum Dilim  Surec')
            elif tur == 'icerik':
                satirlar = {'Dosyalar': ('Diskler   /ram', '[Kök]     '+metin),
                            'Ayarlar': ('Yazı 1x  F2', ('Karşıt' if karsit else 'Normal')+' tema F3  Oto F11'),
                            'Düzenle': (metin,), 'Görüntüleyici': ()}
                for i, satir in enumerate(satirlar.get(ad, ('> '+metin, 'ok' if metin else ''))):
                    yazi(boya, px+8, py+28+i*16, satir)
        if imlec:
            boya(0, 0, 4, bytes.fromhex('ffffff'))
            for r in range(1, 4):
                boya(0, r, 1, bytes.fromhex('ffffff'))
        if karsit:
            for eski, yeni in KARSIT.items():
                veri = veri.replace(eski, yeni)
        sonuc.append(f'EKRAN OZET {tur} {x} {y} {g} {h} {sha256(veri).hexdigest()}'.encode())
    return sonuc
