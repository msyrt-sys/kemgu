"""H6 seri girdi deneyi ve pencere adımları."""
from dalga33_pencere_kahin import kare
from masa_piksel import ILK, model, karsilastir


def yanit(s, komut, beklenen):
    veri = s.komut(komut, sure=20)
    assert beklenen in veri.splitlines(), (komut, beklenen, veri[-220:])
    return veri


def olay(s, komut):
    yanit(s, 'masa '+komut, b'MASA KUYRUK')
    s.bekle(b'MASA ISLENDI\n', sure=20)


def tus(s, kod, mod=0, bas=2, harf=0):
    olay(s, f'tus {kod} {harf} {bas} {mod}')


def fare(s, x, y, bas=0):
    olay(s, f'fare {x} {y} {bas}')


def kayit(s, oku):
    yanit(s, 'masa tus 30 97 2 0', b'HATA masa kayit kapali')
    yanit(s, 'masa fare 50 50 1', b'HATA masa kayit kapali')
    ilk = model(1024, 768)
    assert oku().startswith(ilk[:-24*3072])
    yanit(s, 'masa kayit ac', b'MASA KAYIT ACIK')
    for arg in ('tus', 'tus 0 97 2 0', 'tus 30 55296 1 0', 'tus 30 0 2 16', 'tus 30 0 3 0',
                'fare 1 2', 'fare -1 1 0', 'fare 0 0 8', 'fare 1 1 0 0', 'fare 9223372036854775808 1 0'):
        sonuc = s.komut('masa '+arg)
        assert b'\nHATA masa ' in sonuc and b'MASA KUYRUK' not in sonuc, (arg, sonuc[-180:])
    tus(s, 30, harf=97)
    beklenen = kare([ILK], 1, (0, 0), {1: ['> a']}, gen=1024, yuk=744, denetimler=True, duvar=True)
    assert oku().startswith(beklenen)
    tus(s, 14)
    fare(s, 5000, 44)
    beklenen = model(1024, 768, fare=(1023, 44))
    karsilastir(s.komut('ekran ozet'), oku(), beklenen, 1024, 768)
    fare(s, 0, 0)
    assert oku().startswith(ilk[:-24*3072])
    yanit(s, 'masa kayit kapat', b'MASA KAYIT KAPALI')
    yanit(s, 'masa fare 1 2 1', b'HATA masa kayit kapali')
    yanit(s, 'masa kayit ac', b'MASA KAYIT ACIK')
    assert b'HATA' not in s.komut('masaustu kapat')
    s.bekle(sure=30)
    assert b'HATA' not in s.komut('masaustu ac')
    s.bekle(b'MASAUSTU HAZIR 1024x768\n', sure=45)
    yanit(s, 'masa tus 30 97 2 0', b'HATA masa kayit kapali')
    assert oku().startswith(ilk[:-24*3072])
    print('Kayıt kapalı, bozuk, tuş, konum ve kapatma OK', flush=True)
