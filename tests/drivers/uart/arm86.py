"""Virtio klavye ile RAMFB masaüstü, gerçek FAT ve ortak piksel kâhinleri."""
import gorunum139
from functools import partial
from pathlib import Path
import ramfb_eski
from tempfile import TemporaryDirectory
from time import monotonic

from arm_ramfb_kahin import kabuk_ac
from bekle import bekle
from arm_kabuk_parite import ISTEM
from dalga31_arm_kullanici_kahin import kayit, parola_yurut
from dalga43_arm import EK, tus, piksel_kahini
from masa_eslik import kilit_kontrol, arama_kontrol
from masa_ozet import arm_hazir
from masa_temel import duvar_ornekleri, resim_denetle, rgb, yazi_denetle


def kos(w, imaj=None, *, dongu=None):
    if imaj is None:
        imaj = ramfb_eski.imaj()
    parola = 'yonparola'
    dosyalar = {'sistem': {'kullanicilar': kayit('yon', 1001, 0, parola)},
                'ayarlar': {'sistem.cfg': b'ekran=1024x768\nklavye=us\n'},
                '': {'a-rapor.txt': b'not', 'resim.png': duvar_ornekleri()[0][1],
                     'bozuk.png': duvar_ornekleri()[2][1]}}
    with kabuk_ac(w/'vm', imaj.resolve(), True,
                  dosyalar=dosyalar, ek=EK) as (c, q, _):
        parola_yurut(c, 'giris yon', parola, b'GIRIS yon\n')
        c.yaz(b'baslat masaustu oturum\n')
        assert arm_hazir(c)[0] == b'MASAUSTU HAZIR 1024x768'
        kare, hucre = piksel_kahini(w, c, q)
        bas = partial(tus, q)

        def baslik(x, y, ad):
            hucre(x, y, ad, arka=gorunum139.PNC_ODAK)
            yazi_denetle(kare()[2], x, y, ad, rgb(gorunum139.PNC_ODAK))

        def yaz(s, gizli=False):
            for i, harf in enumerate(s, 1):
                bas(harf)
                if gizli:
                    hucre(32, 64, '*'*i+' ', arka=gorunum139.PNC_ODAK)
            bas('ret')

        def ara(s, ad):
            bas('f', 'ctrl')
            hucre(104, 108, 'Ara ')
            for i, harf in enumerate(s, 1):
                bas(harf)
                hucre(104, 108, 'Ara '+s[:i])
            bas('ret')
            arama_kontrol(hucre, 'aarch64', s, ad)

        def kapat():
            bas('f4', 'alt')

        if dongu:
            dongu(w, c, q, kare, hucre, bas, baslik, ara, kapat)

        baslik(200, 132, 'Terminal')
        for i, ad in enumerate(('e', 'c', 'h', 'o', 'spc', 'a'), 1):
            bas(ad)
            hucre(200, 172, 'echo a'[:i])
        bas('ret')
        hucre(200, 188, 'a')
        bas('l', 'ctrl')
        bas('slash')
        hucre(200, 156, '/')
        bas('esc')
        bas('f2')
        baslik(104, 68, 'Dosyalar')
        ara('rapor', 'a-rapor.txt')
        bas('ret')
        baslik(120, 76, 'Düzenle')
        hucre(120, 100, 'not')
        bas('a')
        hucre(120, 100, 'anot')
        bas('backspace')
        hucre(120, 100, 'not')
        bas('b')
        bas('s', 'ctrl')
        hucre(120, 116, 'Kaydedildi', arka=gorunum139.PANEL)
        kapat()
        baslik(104, 68, 'Dosyalar')
        ara('bozuk', 'bozuk.png')
        bas('ret')
        hucre(104, 108, 'Resim açılamadı')
        # Aynı pencerede ikinci dosya başarıyla açılabilmeli.
        ara('resim', 'resim.png')
        bas('ret')
        baslik(120, 76, 'Görüntüleyici')
        # Alt satırdaki sağ köşenin sunulmasını bekle, sonra tüm resmi karşılaştır.
        son = 3*(403*1024+663)
        renk = duvar_ornekleri()[0][2][-1][-1]
        bekle('Son PNG pikseli', lambda: kare()[2][son:son+3], lambda v: v == renk, surec=c.surec)
        resim_denetle(kare()[2], 'aarch64')
        kapat()
        baslik(104, 68, 'Dosyalar')
        kapat()
        bas('f1')
        baslik(104, 68, 'Ayarlar')
        hucre(104, 92, 'Yazı 1', arka=gorunum139.PANEL)
        bas('ret')
        hucre(104, 92, 'Yazı 2', arka=gorunum139.PANEL, olcek=2)
        bas('ret')
        hucre(104, 92, 'Yazı 1', arka=gorunum139.PANEL)
        kapat()
        bas('f4')
        baslik(104, 68, 'Görev yöneticisi')
        hucre(104, 92, 'Bellek ')
        hucre(104, 108, 'Serbest ')
        bas('f2')
        hucre(104, 108, 'Ağ bayt ')
        kapat()
        baslik(200, 132, 'Terminal')
        kilit_kontrol(bas, hucre)
        c.yaz(b'q')
        yaz('yanlis', True)
        hucre(32, 80, 'Parola yanlış', arka=gorunum139.PASIF)
        yaz(parola, True)
        baslik(200, 132, 'Terminal')
        hucre(200, 188, 'a')
        assert parola.encode() not in c.seri.read_bytes()
        c.yaz(b'q')
        c.bekle(ISTEM)
        c.komut('cat /ev/a-rapor.txt', b'bnot\n')
        c.komut('echo canli', b'canli\n')
        print('H6 ARM64 altı uygulama, arama, kilit ve kalıcı kayıt geçti')


if __name__ == '__main__':
    t = monotonic()
    with TemporaryDirectory(dir='build', prefix='a86-') as dizin:
        kos(Path(dizin))
    print('H6 RAMFB saniye', round(monotonic()-t, 2))
