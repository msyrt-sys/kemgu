"""Gerçek QEMU'da fiziksel betik satırları, izleme ve ilk hatada durma."""
import argparse
from pathlib import Path

from boru_kahin import BoruConsole
from calisma_dizini import calisma_dizini
from dalga12_kahin import boot
from dalga43_surec import CEKIRDEK, cekirdek_derle
from surec_imaj import imajlar


def kos(w):
    u, n, s = imajlar(w, {}, dosyalar={
        'iz.ks': b'# yorum\r\n\r\necho bir\r\ncat /ev/yok\r\necho iki',
        'dur.ks': b'echo basla\nhata_durdur\n# yorum\ncat /ev/yok\necho ulasma\n',
        'eksik.ks': b'# yorum\niken echo basla\necho ulasma\n',
        'iki.ks': b'echo bir; cat /ev/yok; echo iki\n',
        'dis.ks': b'# dis\necho dis\n\n# cagri\ncalistir -e /ev/veri/ic.ks\necho ulasma\n',
        'ic.ks': (
            '# iç\n\neğer koşul -f /ev/veri/dis.ks\n  cat /ev/yok\n'
            'değilse\n  echo yanlış\nson\n'
        ).encode(),
        'girdi.ks': 'oku METIN <<ETIKET\nağaç\nETIKET\necho $METIN\ncat /ev/yok\n'.encode(),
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
        c.run('calistir -x -e /ev/veri/dis.ks',
              ('+ 2 echo dis\ndis\n+ 5 calistir -e /ev/veri/ic.ks\n'
               '+ 3 koşul -f /ev/veri/dis.ks\n+ 4 cat /ev/yok\n').encode() + hata)
        c.run('echo $?', b'1\n')
        c.run('calistir -x -e /ev/veri/girdi.ks',
              '+ 1 oku METIN\n+ 4 echo $METIN\nağaç\n+ 5 cat /ev/yok\n'
              'HATA betik satir 5: bulunamadi\n'.encode())
    print('Satır konumu, CRLF, aynı satırda komutlar ve ilk hatada durma doğrulandı')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('dizin', nargs='?', type=Path)
    p.add_argument('--derleyici')
    p.add_argument('--kaynak', type=Path, default=CEKIRDEK)
    a = p.parse_args()
    if a.derleyici:
        with calisma_dizini(prefix='d52-iz-') as tmp:
            w = Path(tmp)
            cekirdek_derle(w, a.derleyici, a.kaynak)
            kos(w)
    elif a.dizin:
        kos(a.dizin.resolve())
    else:
        p.error('dizin veya --derleyici gerekli')
