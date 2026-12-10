"""Hücre hesaplarını, RAW CSV'yi ve döngü tanısını QEMU içinde sınar."""
import csv
import io
from decimal import Decimal
from pathlib import Path
import re
import sys

from ag_arac_kahin import komut
from boru_kahin import BoruConsole
from dalga12_fat import Fat
from dalga12_kahin import boot
from surec_imaj import imajlar

GIRDI = b'1,10,=A1+B2,"x,y"\r\n2,20,=TOPLA(A1:A3),"once ""sonra"""\r\n3,-1.25,=C1+C2,"satir\r\niki"\r\n'
DOSYALAR = {'hesap.csv': GIRDI, 'dongu.csv': b'=B1,=TOPLA(A1:A1)\n',
            'basvuru.csv': b'1,=Z1\n', 'tasir.csv': b'2147483648,=A1\n'}


def hesap(ham):
    satir = ham.decode().splitlines()
    assert len(satir) >= 3, ham
    sayilar = [[s.strip() for s in x.split(' | ')] for x in satir[:3]]
    beklenen = [Decimal('1')+20, sum(Decimal(x) for x in (1,2,3))]
    beklenen.append(sum(beklenen))
    assert [Decimal(xs[2]) for xs in sayilar] == beklenen, ham
    assert [xs[3] for xs in sayilar] == ['x,y','once "sonra"',r'satir\r\niki'], ham


def kos(w):
    u,n,s = imajlar(w, {'tablo.elf':(w/'tablo.elf').read_bytes()}, dosyalar=DOSYALAR)
    with boot(w,u[0],n,s,ag_aygitlari=('-nic','none')) as (q,p,seri):
        c = BoruConsole(w,q,p,seri)
        komut(c,'bagla --yazilabilir usb0p2')
        hesap(komut(c,'tablo /ev/veri/hesap.csv --hesapla'))
        hesap(komut(c,'tablo /ev/veri/hesap.csv --kaydet /diskler/usb0p2/kopya.csv'))
        hesap(komut(c,'tablo /diskler/usb0p2/kopya.csv --hesapla'))
        d = komut(c,'tablo /diskler/usb0p2/kopya.csv')
        assert b'=A1+B2' in d and b'=TOPLA(A1:A3)' in d, d
        d = komut(c,'tablo /ev/veri/dongu.csv --kaydet /diskler/usb0p2/reddet.csv')
        assert b'tablo dongusel basvuru\n' in d and re.search(rb'cikis=1\]',d),d
        d = komut(c,'tablo /ev/veri/basvuru.csv --hesapla')
        assert b'tablo hucre basvurusu\n' in d and re.search(rb'cikis=1\]',d),d
        d = komut(c,'tablo /ev/veri/tasir.csv --hesapla')
        assert b'tablo sayi siniri\n' in d and re.search(rb'cikis=1\]',d),d
        c.expected=c.output()
        c.shutdown()
    fat = Fat(u[1].read())
    def csv_oku(b):
        return list(csv.reader(io.StringIO(b.decode(), newline=''),strict=True))
    assert csv_oku(fat.get('/kopya.csv')) == csv_oku(GIRDI)
    assert 'reddet.csv' not in fat.directory(fat.root)
    print('Hesap tablosu: formüller, tırnaklı CSV gidiş dönüşü, döngü ve sınırlar doğrulandı')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
