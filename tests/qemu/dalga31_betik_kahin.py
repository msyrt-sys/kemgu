"""Gerçek QEMU'da fiziksel betik satırları, izleme ve ilk hatada durma."""
from pathlib import Path
import sys

from boru_kahin import BoruConsole
from dalga12_kahin import boot
from surec_imaj import imajlar


def kos(w):
    u, n, s = imajlar(w, {}, dosyalar={
        'iz.ks': b'# yorum\r\n\r\necho bir\r\ncat /ev/yok\r\necho iki',
        'dur.ks': b'echo basla\nhata_durdur\n# yorum\ncat /ev/yok\necho ulasma\n',
        'eksik.ks': b'# yorum\niken echo basla\necho ulasma\n',
        'iki.ks': b'echo bir; cat /ev/yok; echo iki\n',
    })
    with boot(w, u[0], n, s, ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)
        hata = b'HATA betik satir 4: bulunamadi\n'
        c.run('calistir -x /ev/veri/iz.ks',
              b'+ 3 echo bir\nbir\n+ 4 cat /ev/yok\n' + hata + b'+ 5 echo iki\niki\n')
        c.run('calistir -e -x /ev/veri/iz.ks', b'+ 3 echo bir\nbir\n+ 4 cat /ev/yok\n' + hata)
        c.run('echo $?', b'1\n')
        c.run('calistir -x /ev/veri/dur.ks', b'+ 1 echo basla\nbasla\n+ 2 hata_durdur\n+ 4 cat /ev/yok\n' + hata)
        c.run('calistir /ev/veri/iz.ks', b'bir\n' + hata + b'iki\n')
        c.run('calistir -x /ev/veri/iki.ks',
              b'+ 1 echo bir\nbir\n+ 1 cat /ev/yok\nHATA betik satir 1: bulunamadi\n+ 1 echo iki\niki\n')
        c.run('calistir -x -e /ev/veri/iki.ks',
              b'+ 1 echo bir\nbir\n+ 1 cat /ev/yok\nHATA betik satir 1: bulunamadi\n')
        c.run('calistir /ev/veri/eksik.ks', b'HATA betik satir 2: betik son eksik\n')
        c.run('hata_durdur', b'HATA hata_durdur betik icinde argumansiz\n')
    print('Satır konumu, CRLF, aynı satırda komutlar ve ilk hatada durma doğrulandı')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
