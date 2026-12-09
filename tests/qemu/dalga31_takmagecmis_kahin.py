"""QEMU klavyesiyle takma ad konumları ve geçmiş seçimi."""
from pathlib import Path
import sys

from boru_kahin import BoruConsole
from dalga12_kahin import boot
from surec_imaj import imajlar


def kos(w):
    u, n, s = imajlar(w, {})
    with boot(w, u[0], n, s, ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)
        c.run('echo merhaba bir', b'merhaba bir\n')
        c.run('echo iki', b'iki\n')
        c.run('echo merhaba uc', b'merhaba uc\n')
        c.run('gecmis ara merhaba', b'1 echo merhaba bir\n3 echo merhaba uc\n')
        c.run('!-3', b'merhaba bir\n')
        c.run('!2', b'iki\n')
        c.run('!-0', b'HATA gecmis numarasi yok\n')
        c.run('!-6', b'HATA gecmis numarasi yok\n')
        c.run('geçmiş ara yok', b'HATA gecmis eslesme yok\n')
        c.run('gecmis ara merhaba', b'1 echo merhaba bir\n3 echo merhaba uc\n4 echo merhaba bir\n')
        c.run('takma ters=echo $# $2 $1')
        c.run('ters ilk son', b'2 son ilk\n')
        c.run('takma uc=echo bas$3son')
        c.run('uc ilk', b'basson\n')
        c.run('takma gun=echo')
        c.run('gun merhaba', b'merhaba\n')
        c.run('ayarla AD=deger')
        c.run('takma deg=echo $2 $AD $1')
        c.run('deg bir iki', b'iki deger bir\n')
    print('Mutlak ve sondan geçmiş seçimi, metin araması ve takma ad konumları doğrulandı')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
