"""Gerçek QEMU'da zamanlayıcı çalışırken konağın monoton saatiyle ölçüm."""
from pathlib import Path
import sys
from time import monotonic

from boru_kahin import BoruConsole
from dalga12_kahin import boot, wait_for
from surec_imaj import imajlar


def bekle(c, p, veri, ilk, alt, ust=4):
    c.expected += veri
    wait_for(p, lambda: c.output() == c.expected, seconds=ust)
    sure = monotonic() - ilk
    assert alt <= sure < ust, (sure, veri)
    print(f'Zamanlanan iş {sure:.3f} sn içinde tamamlandı')


def kos(w):
    u, n, s = imajlar(w, {})
    with boot(w, u[0], n, s, ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)
        c.run('zamanla 0.01 echo vakit', b'ZAMANLA kayit 1\n')
        bekle(c, p, b'ZAMANLA calisti 1\nvakit\n', monotonic(), .30)
        c.run('zamanla 1 echo ulasma', b'ZAMANLA kayit 2\n')
        c.run('zamanla listele', b'ZAMANLA 2 echo ulasma\n')
        c.run('zamanla iptal 2', b'ZAMANLA iptal 2\n')
        c.run('zamanla listele')
        c.run('zamanla iptal 2', b'HATA zamanla is bulunamadi\n')
        c.run('zamanla 0 echo yanlis',
              b'HATA zamanla <dakika> <komut> | listele | iptal <no>\n')
        c.run('cd /ev')
        c.run('ayarla AD=son')
        c.run('zamanla 0.05 yaz zaman.txt $AD', b'ZAMANLA kayit 3\n')
        ilk = monotonic()
        c.run('cd /ram')
        c.run('ayarla AD=yeni')
        bekle(c, p, b'ZAMANLA calisti 3\n', ilk, 2.4, ust=6)
        c.run('pwd', b'/ram\n')
        c.run('cat /ev/zaman.txt', b'yeni\n')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
