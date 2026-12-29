"""ARM64 üzerinde 100 gerçek belge turunu tek oturumda bir saate yay."""
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from time import monotonic, sleep

from bekle import bekle
from cizim135 import kos, OLAY


def izle(c, oku, sure=3600):
    turlar = []
    for i in range(100):
        no = len(OLAY) + (i+1)*5
        desen = rb'IS135 %d (\d+) (\d+) ok\nBELLEK139 (\d+)\n' % no
        satir = bekle(str(no), lambda: re.search(desen, oku()), sure=30, surec=c.p)
        if not i:
            bas = monotonic()
        gecen = monotonic()-bas
        turlar.append(tuple(map(int, satir.groups())))
        print('Tur139', i+1, round(gecen, 3), *turlar[-1], flush=True)
        if i < 99:
            sleep(max(0, bas+sure*(i+1)/99-monotonic()))
            c.vurus('ret')
    assert gecen >= sure
    for ad, deger in zip(('piksel', 'glif', 'bellek'), zip(*turlar)):
        # En küçük kareler eğiminin işareti. İlk turu da kapsa.
        egim = sum((2*i-99)*v for i, v in enumerate(deger))
        print(ad, min(deger), max(deger), deger[-1]-deger[0], egim)
        assert min(deger) > 0 and egim <= 0 and deger[-1] <= deger[0], ad


if __name__ == '__main__':
    with TemporaryDirectory(dir='build', prefix='oturum139-') as td:
        kos(Path(td).resolve(), True, izle)
        print('Oturum 139 OK')
