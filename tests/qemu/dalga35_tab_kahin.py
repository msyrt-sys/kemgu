"""Gerçek klavyeyle komut ve yol tamamlamasını seri çıktıdan doğrular."""
from pathlib import Path
import sys

from bekle import tam_seri
from boru_kahin import BoruConsole
from dalga12_kahin import boot
from duzenle_kahin import yaz
from surec_imaj import imajlar


def kos(w):
    usb, nvme, sata = imajlar(w, {})
    with boot(w, usb[0], nvme, sata, klavye='ps2', ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)

        def bekle(veri):
            c.expected += veri
            tam_seri('Dalga 35 Tab', c.output, c.expected, p, 12)

        def tamamla(satir, sonraki, cikti, *, sagda=0, liste=None):
            yaz(c, satir)
            for _ in range(sagda):
                c.vurus('left')
            c.vurus('tab')
            if liste:
                bekle(liste)
            yaz(c, sonraki)
            c.vurus('ret')
            bekle(cikti + b'KABUK_HAZIR\n')

        tamamla('ec', ' merhaba', b'merhaba\n')
        tamamla('echo ikinci', '', b'ikinci\n', sagda=len('ho ikinci'))
        c.run('mkdir /ev/tab', b'')
        c.run('mkdir /ev/tab/dizin', b'')
        c.run('yaz /ev/tab/dizin/ic.txt icerik', b'')
        c.run('yaz /ev/tab/alfa.txt ilk', b'')
        c.run('yaz /ev/tab/alfa2.txt ikinci', b'')
        tamamla('cat /ev/tab/al', '.txt', b'ilk\n', liste=b'alfa.txt\nalfa2.txt\n')
        tamamla('cat /ev/tab/dizi/ic.txt', '', b'icerik\n', sagda=len('zi/ic.txt'))
        tamamla('cat /ev/tab/olmayan', '.txt', b'HATA bulunamadi\n')
        c.shutdown()
    print('TAB OK komut, tek yol, ortak önek, aday listesi, imleç ortası ve eşleşme yok')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
