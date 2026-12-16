"""QEMU yönetici grubunu, tek çağrı sınırını ve FAT günlük kaydını sınar."""
from pathlib import Path
import sys

from boru_kahin import BoruConsole
from dalga12_fat import Fat
from dalga12_kahin import boot
from dalga31_kullanici_kahin import parola_komut
from surec_imaj import imajlar


def kos(w):
    u, n, s = imajlar(w, {}, ek_dizinler={'sistem': {'onay': b'onayli\n'}})
    with boot(w, u[0], n, s, ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)
        parola_komut(c, 'kullanici ekle ada 1000 42 /ev', 'yerelparola')
        parola_komut(c, 'kullanici ekle bora 1001 0 /ev', 'digerparola')
        c.run('kullanici yonetici ada 1')
        c.run('kullanici yonetici bora 0')
        c.run('kullanici yonetici ada 2', b'HATA yonetici biti 0 veya 1\n')
        parola_komut(c, 'giris ada', 'yerelparola', b'GIRIS ada\n')
        c.run('cat /sistem/onay', b'HATA EACCES: izin reddedildi\n')
        c.run('yonetici kimlik; kimlik', b'ada 0 42\nada 1000 42\n')
        c.run('yonetici cat /sistem/onay', b'onayli\n')
        c.run('yonetici cat /sistem/yok', b'HATA bulunamadi\n')
        c.run('yonetici kaynak /ev/betik', b'HATA yonetici komutu desteklenmiyor\n')
        c.run('yonetici bicimle --metin %s veri', b'HATA yonetici komutu desteklenmiyor\n')
        c.run('yonetici kullanici yonetici ada 0')
        c.run('yonetici kimlik', b'HATA EACCES: izin reddedildi\n')
        c.run('cikis', b'GIRIS HAZIR\n')
        parola_komut(c, 'giris bora', 'digerparola', b'GIRIS bora\n')
        c.run('yonetici kimlik', b'HATA EACCES: izin reddedildi\n')
        c.run('kimlik', b'bora 1001 0\n')
        c.run('sync')
    kayitlar = Fat(u[1].read()).get('/SISTEM/kullanicilar').splitlines()
    assert len(kayitlar[0].split(b':')) == 6 and kayitlar[1].endswith(b':0'), kayitlar
    log = Fat(u[1].read()).get('/SISTEM/yonetici.log')
    satirlar = [satir.split() for satir in log.splitlines()]
    assert [a[1:] for a in satirlar] == [
        [b'ada', b'1000', komut] for komut in (b'kimlik', b'cat', b'cat', b'kullanici')
    ], log
    assert all(int(a[0]) > 0 for a in satirlar), log
    print('Yönetici biti, tek komutluk yetki ve kalıcı denetim günlüğü doğrulandı')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
