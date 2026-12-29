"""107 kâhinlerini derlenebilir tekil bozmalara ve bozuk kayıtlara karşı sına."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import dalga76
from dalga43_surec import cekirdek_derle
from gecikme107 import CEKIRDEK, degis, kos as gecikme
from pxe107 import konuk, salt_okunur, sizinti
from yuk.uzun107 import baslat, dogrula, karar, komut


def yakala(ad, hata, parca, dene):
    try:
        dene()
    except hata as e:
        if parca not in str(e):
            raise
        print('Sabotaj yakalandı', ad, flush=True)
        return
    raise AssertionError('Sabotaj kaçtı '+ad)


def pxe(w, eski, yeni, dene):
    kaynak = w/CEKIRDEK.name
    kaynak.write_text(degis(CEKIRDEK.read_text(encoding='utf-8'), eski, yeni), encoding='utf-8')
    with patch.object(dalga76, 'derle', lambda d, c: cekirdek_derle(d, 'build/'+c, kaynak)):
        with konuk(w/'pxe') as (s, _):
            dene(s)


def masa(w, eski, yeni, beklenen):
    kaynak = w/'masaustu.kem'
    kaynak.write_text(degis(Path('test/kullanici/masaustu.kem').read_text(encoding='utf-8'),
                            eski, yeni), encoding='utf-8')
    yakala(eski, AssertionError, beklenen, lambda: gecikme(w, 'build/codegen', 1, kaynak))


def kayit():
    dizi = [dict(tur=i, sn=60*i, ms=60000*i, heap=2026, cerceve=17, fd=1, soket=1)
            for i in range(1, 61)]
    assert karar(dizi, 60)['durum'] == 'YEŞİL'
    sizinti(dizi)
    for alan, deger in (('tur', 12), ('sn', 3660), ('ms', 0)):
        bozuk = [*dizi[:-1], dict(dizi[-1], **{alan: deger})]
        yakala(alan, ValueError, 'Kesinti', lambda: karar(bozuk, 60))
    yakala('eksik', ValueError, 'Eksik', lambda: karar(dizi[:-1], 60))
    for kod in (b'PANIK:', b'KERNEL PANIC', b'KEMGU EFI GIRIS'):
        yakala(kod, ValueError, 'panik', lambda: dogrula(kod+b'\nKABUK_HAZIR\n'))


def yazma(s):
    komut(s, 'ls /ev/bin', b'SUNUCU.ELF')
    yakala('yazılabilir kök', AssertionError, 'yaz /ev/deneme.txt',
           lambda: salt_okunur(s, 'yaz /ev/deneme.txt x'))
    komut(s, 'cat /ev/deneme.txt', b'\nx\n')


def usb(s):
    yakala('USB hizmeti dilim almıyor', TimeoutError, 'HTTP dinliyor 8080',
           lambda: baslat(s, '/diskler/usb0p2/BIN/sunucu.elf http /ram &'))
    komut(s, 'ps -kaynak', b'sunucu.elf')


if __name__ == '__main__':
    kayit()
    for dene, arg in (
        (pxe, ('k.yazilabilir=yanlış;\n                            dizi_yaz',
               'k.yazilabilir=doğru;\n                            dizi_yaz', yazma)),
        (pxe, ('değil ks_etkin_mi() veya değil ks_adim(&değişken p,x,&değişken h,&değişken tr)',
               'doğru', usb)),
        (masa, ('tum: mantıksal=h.taban==0 veya h.menu_sol', 'tum: mantıksal=doğru veya h.menu_sol', 'piksel sayısı')),
        (masa, ('a.x<h.menu_sol+MENU_GEN', 'a.x<h.menu_sol', 'piksel'))):
        with TemporaryDirectory(dir='build', prefix='s107-') as td:
            dene(Path(td).resolve(), *arg)
    print('Sabotaj 107 OK')
