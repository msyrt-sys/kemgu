"""Aynı hareketi iki ayrı konukta yap. Kapanıştaki gerçek FAT kaydını karşılaştır."""
import gorunum139
from functools import partial
from hashlib import sha256
from pathlib import Path
import ramfb_eski
from tempfile import TemporaryDirectory
import struct
import zlib

from arm_ramfb_kahin import kabuk_ac
from arm_kabuk_parite import ISTEM
from dalga43_arm import EK, git, sol, tus, tikla, piksel_kahini, veri_fat
from bekle import bekle
from masa_ozet import arm_hazir
from masa_temel import alan, duvar_ornekleri, resim_beklenen, resim_denetle

BOY = (1024, 768)


def durum(kayit, n):
    assert len(kayit) == 32 + 1080*n
    assert struct.unpack_from('<QQQ', kayit) == (0x333453414d4d454b, n, n)
    assert zlib.crc32(kayit[:-8]) == struct.unpack_from('<Q', kayit, len(kayit)-8)[0]
    return [struct.unpack_from('<6Q', kayit, 24+1080*i) for i in range(n)]


def dene(w, yol):
    sonuc = bytearray()
    dosyalar = {'': {'yazi.txt': b'not', 'resim.png': duvar_ornekleri()[0][1]},
                'ayarlar': {'sistem.cfg': b'ekran=1024x768\n'}}
    with kabuk_ac(w/'vm', ramfb_eski.imaj().resolve(), True,
                  dosyalar=dosyalar, ek=EK) as (c, q, _):
        c.yaz(b'baslat masaustu oturum\n')
        hazir = arm_hazir(c)[0]
        assert hazir == b'MASAUSTU HAZIR 1024x768', hazir
        kare, hucre = piksel_kahini(w, c, q)
        bas = partial(tus, q)

        def odak(x, y):
            hucre(x+8, y+4, 'Terminal', arka=gorunum139.PNC_ODAK)

        def renk(x, y, rgb):
            i = 3*(y*1024+x)
            bekle('Başlık veya kenar', lambda: kare()[2][i:i+3].hex(), lambda s: s == rgb,
                  surec=c.surec)

        def surukle(x, y, dx, dy):
            git(q, x, y, *BOY)
            sol(q, True)
            git(q, x+dx, y+dy, *BOY)
            sol(q, False)
            git(q, 990, 700, *BOY)

        odak(192, 128)
        if yol == 'yuk':
            for no in range(3, 33):
                bas('n', 'ctrl')
                odak(48+no*16, 40+no*8)
            bas('n', 'ctrl')
            bas('a')
            hucre(568, 340, 'a')
        else:
            if yol == 'klavye':
                bas('tab', 'alt')
            else:
                tikla(q, 98, 121, *BOY)
            odak(64, 64)
            if yol == 'klavye':
                bas('right', 'alt')
                bas('down', 'alt')
            else:
                surukle(120, 74, 8, 16)
            odak(72, 80)
            if yol == 'klavye':
                bas('right', 'alt', 'shift')
                bas('down', 'alt', 'shift')
            else:
                surukle(342, 238, 8, 16)
            renk(351, 255, '72839a')
            if yol == 'klavye':
                bas('f1')
            else:
                tikla(q, 800, 754, *BOY)
            hucre(104, 68, 'Ayarlar', arka=gorunum139.PNC_ODAK)
            sonuc.extend(alan(kare()[2], 104, 68, 56, 16))
            if yol == 'klavye':
                for i, ad in enumerate(('Koyu tema', 'Duvar Varsayılan', 'Klavye Türkçe Q',
                                        'UTC farkı', 'Ağ DHCP', 'Sabit IPv4 adresi', 'RAMFB 1024x768'), 1):
                    bas('tab')
                    hucre(104, 92+16*i, ad, arka=gorunum139.PANEL)
                for x in (604, 630):
                    bas('tab')
                    renk(x, 67, 'ffffff')
                bas('ret')
            else:
                tikla(q, 644, 76, *BOY)
            odak(72, 80)
            klavye = yol == 'klavye'

            def tik(x, y):
                tikla(q, x, y, *BOY)

            def izle(x, y, ad, arka=gorunum139.PNC_ODAK):
                hucre(x, y, ad, arka=arka)
                sonuc.extend(alan(kare()[2], x, y, 8*len(ad), 16))

            def kapat(x=644, y=76):
                if klavye:
                    bas('f4', 'alt')
                else:
                    tik(x, y)

            # İki ayrı yolda aynı dosya, pencere ve görünür içerik.
            izle(80, 84, 'Terminal')
            if klavye:
                bas('f2')
            else:
                tik(900, 754)
            izle(104, 68, 'Dosyalar')
            hucre(104, 108, 'Aç')
            for ad, sira, adim in [('yazi.txt', 3, 3), ('resim.png', 4, 1)]:
                y = 124 + 16*sira
                if klavye:
                    for _ in range(adim):
                        bas('tab')
                else:
                    tik(122, y+5)
                izle(104, y, ad, gorunum139.PANEL)
                if klavye:
                    bas('ret')
                else:
                    tik(111, 113)
                if ad.endswith('.txt'):
                    izle(120, 76, 'Düzenle')
                    # Metin girişi ortak, kaydetme ve pencere yönetimi ayrı.
                    bas('a')
                    izle(120, 100, 'anot', gorunum139.IC)
                    if klavye:
                        bas('tab')
                        renk(120, 131, 'e6eef5')
                        bas('ret')
                    else:
                        tik(130, 120)
                    izle(120, 116, 'Kaydedildi', gorunum139.PANEL)
                else:
                    izle(120, 76, 'Görüntüleyici')
                    yer, tam = resim_beklenen('aarch64')
                    bekle('PNG bütünü', lambda: alan(kare()[2], *yer), lambda v: v == tam, surec=c.surec)
                    b = kare()[2]
                    resim_denetle(b, 'aarch64')
                    sonuc.extend(alan(b, 120, 100, 544, 304))
                kapat(660, 84)
                hucre(104, 68, 'Dosyalar', arka=gorunum139.PNC_ODAK)
            kapat()
            odak(72, 80)
            hucre(696, 748, 'Görev', arka=gorunum139.PASIF)
            if klavye:
                bas('f4')
            else:
                tik(708, 754)
            izle(104, 68, 'Görev yöneticisi')
            hucre(104, 108, 'Serbest ')
            if klavye:
                bas('tab')
                renk(104, 139, 'e6eef5')
                bas('ret')
            else:
                tik(122, 130)
            izle(104, 108, 'Ağ bayt ', gorunum139.IC)
            kapat()
            odak(72, 80)
        c.yaz(b'q')
        c.bekle(ISTEM)
    fat = veri_fat(w/'vm/disk.img')
    kayit = fat.get('/AYARLAR/masa.dat')
    if yol == 'yuk':
        sira = durum(kayit, 32)
        assert sira[-1] == (1, 560, 296, 272, 160, 0)
        assert len(set(sira)) == 32
    else:
        assert durum(kayit, 2) == [(1, 192, 128, 272, 160, 0), (1, 72, 80, 280, 176, 0)]
    print('H6 durum', yol, sha256(kayit).hexdigest(), flush=True)
    if yol != 'yuk':
        belge = fat.get('/yazi.txt')
        assert belge == b'anot'
        sonuc.extend(belge)
        sonuc.extend(kayit)
        print('H6 uygulamalar', yol, sha256(sonuc).hexdigest(), flush=True)
    return sonuc


if __name__ == '__main__':
    sonuc = {}
    for yol in ['klavye', 'fare', 'yuk']:
        with TemporaryDirectory(dir='build', prefix='p89-') as tmp:
            sonuc[yol] = dene(Path(tmp).resolve(), yol)
    assert sonuc['klavye'] == sonuc['fare']
