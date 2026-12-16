"""Gerçek QEMU'da kullanıcı dosyasının baytlarını Python hashlib ile denetler."""
from hashlib import sha256
from pathlib import Path
import sys
from time import monotonic

from ag_arac_kahin import komut
from boru_kahin import BoruConsole
from dalga12_fat import Fat
from dalga12_kahin import boot, wait_for
from surec_imaj import imajlar


def parola_komut(c, komut, parola, sonuc=b''):
    c.input(komut)
    bek = c.expected + b'PAROLA\nOKU HAZIR\n'
    wait_for(c.p, lambda: c.output() == bek)
    c.input(parola)
    bas = monotonic()
    c.expected = bek + sonuc + b'KABUK_HAZIR\n'
    wait_for(c.p, lambda: c.output() == c.expected)
    return monotonic() - bas


def ekle(c, ad, uid, parola, sonuc=b''):
    parola_komut(c, f'kullanici ekle {ad} {uid} 100', parola, sonuc)


def kos(w):
    u, n, s = imajlar(w, {})
    with boot(w, u[0], n, s, ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)
        komut(c, 'bagla --yazilabilir usb0p2')
        c.expected = c.output()
        c.run('kullanici listele')
        c.run('kullanici ekle ada 65536 100 /ev/ada', b'HATA kullanici kimligi\n')
        ekle(c, 'ada', 1000, 'kisa', b'HATA parola 8-128 bayt\n')
        ekle(c, 'ada', 1000, 'yerelparola')
        c.run('mkdir /ev/bora')
        ekle(c, 'bora', 1001, 'yerelparola', b'HATA ev yolu zaten var\n')
        c.run('rmdir /ev/bora')
        ekle(c, 'bora', 1001, 'yerelparola')
        c.run('kullanici ekle cem 1000 100 /ev/cem', b'HATA kullanici adi veya uid var\n')
        c.run('kullanici listele', b'ada 1000 100 /ev/ada\nbora 1001 100 /ev/bora\n')
        c.run('sync')
        iki = Fat(u[1].read()).get('/sistem/kullanicilar').splitlines()
        tuzlar = [satir.split(b':')[4] for satir in iki]
        assert len(tuzlar) == 2 and tuzlar[0] != tuzlar[1], iki
        c.run('kullanici sil bora')
        c.run('kullanici sil bora', b'HATA kullanici bulunamadi\n')
        c.run('kullanici listele', b'ada 1000 100 /ev/ada\n')
        c.run('sync')
        assert b'yerelparola' not in c.output() and b'kisa' not in c.output()
    fat = Fat(u[1].read())
    assert isinstance(fat.get('/ada'), dict) and isinstance(fat.get('/bora'), dict)
    b = fat.get('/sistem/kullanicilar')
    assert b.endswith(b'\n'), b
    ad, uid, gid, ev, tuz, ozet = b[:-1].split(b':')
    assert (ad, uid, gid, ev) == (b'ada', b'1000', b'100', b'/ev/ada')
    assert len(tuz) == 32 and len(bytes.fromhex(tuz.decode())) == 16
    assert ozet == sha256(tuz + b'yerelparola').hexdigest().encode(), b
    with boot(w, u[0], n, s, ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = BoruConsole(w, q, p, seri, acilis_cikti=b'GIRIS HAZIR\n')
        parola_komut(c, 'giris ada', 'yerelparola', b'GIRIS ada\n')
        c.run('kimlik', b'ada 1000 100\n')
        c.run('pwd', b'/ev/ada\n')
    print('Kullanıcı kaydı ve yeniden açılış, parola özeti ve hata şekilleri doğrulandı')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
