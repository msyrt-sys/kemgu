"""CSV sütun toplamı ve süzgeci Python csv ve Decimal ile karşılaştır."""
import csv
from decimal import Decimal
from io import StringIO
import os
from pathlib import Path
import sys

from boru_kahin import BoruConsole
from dalga12_kahin import boot
from surec_elf import derle
from surec_imaj import imajlar


VERI = 'ad,sehir,adet,bedel\r\nB,izmir,-2,1.250\r\nÇam,ankara,111,6.700\r\nA,izmir,7,-3.125\r\n'
HATALI = b'ad,adet\nX,iki\n'


def model(sehir, sutunlar, sirala):
    bas, *satirlar = csv.reader(StringIO(VERI))
    if sehir is not None:
        satirlar = [x for x in satirlar if x[1] == sehir]
    if sirala:
        satirlar.sort(key=lambda x: x[0])
    en = [max(map(len, kol)) for kol in zip(bas, *satirlar)]
    tablo = [' | '.join(a.ljust(en[i]) if i + 1 < len(s) else a for i, a in enumerate(s))
             for s in (bas, *satirlar)]
    for i in sutunlar:
        toplam = sum((Decimal(s[i - 1]) for s in satirlar), Decimal())
        tablo.append(f'TOPLAM {i} {toplam:.3f}')
    return ('\n'.join(tablo) + '\n').encode()


def kos(w):
    p = w / 'tablo.elf'
    derle(os.environ['SUREC_KAHIN_DERLEYICI'], 'test/kullanici/tablo.kem', p)
    u, n, s = imajlar(w, {'tablo.elf': p.read_bytes(), 'veri.csv': VERI.encode(), 'hata.csv': HATALI})
    with boot(w, u[0], n, s, ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)
        c.run('cd /diskler/usb0p2/bin')
        c.run('calistir tablo.elf veri.csv --suz 2 izmir --toplam 3 --toplam 4 --sirala 1',
              model('izmir', (3, 4), True) + b'[tablo.elf pid=1 cikis=0]\n')
        c.run('calistir tablo.elf veri.csv --suz 2 yok --toplam 4',
              model('yok', (4,), False) + b'[tablo.elf pid=2 cikis=0]\n')
        c.run('calistir tablo.elf veri.csv --toplam 3',
              model(None, (3,), False) + b'[tablo.elf pid=3 cikis=0]\n')
        c.run('calistir tablo.elf veri.csv --toplam 5',
              b'tablo gecersiz sutun\n[tablo.elf pid=4 cikis=2]\n')
        c.run('calistir tablo.elf hata.csv --toplam 2',
              b'tablo sayisal olmayan alan\n[tablo.elf pid=5 cikis=1]\n')
    print('CSV: Python Decimal, negatif, boş sonuç ve geçersiz sütun doğrulandı')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
