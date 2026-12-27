"""ARM64 Enter, PID, başlık ve iki gerçek virtio tuşunu aynı konak saatiyle ölç."""
import os
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory
from time import monotonic_ns

from dalga43_arm import tus
from masa100 import hucre
from olcum104 import ADET, arm
from surec_elf import derle


def olc(w, elf, cpu):
    tuslar = []
    yuk = [os.getloadavg()[0]]

    def gozle(c):
        # Her tuştan önce farklı bir satır gerekir. Tablet.vurus içindeki
        # sabit 20 ms beklemeyi QMP → piksel aralığına katma.
        hucre(c, 72, 92, '> ')
        satir = '> '
        ornek = []
        for harf in 'xy':
            satir += harf
            bas = monotonic_ns()
            tus(c.q, harf)
            hucre(c, 72, 92, satir)
            ornek.append((monotonic_ns()-bas)/1e6)
        tuslar.append(ornek)
        yuk.append(os.getloadavg()[0])
        print(cpu, 'vCPU tuş → RAMFB ms', *ornek, 'yük', yuk[-1], flush=True)

    sonuc = arm(w, elf, cpu=cpu, gozle=gozle)
    assert len(sonuc) == len(tuslar) == ADET
    zaman = []
    for (pid, cerceve, ilk), (x, y) in zip(sonuc, tuslar, strict=True):
        assert 0 < pid < ilk and min(cerceve, x, y) > 0
        zaman.append((pid, ilk-pid, ilk, x, y))
    print(cpu, 'vCPU', ADET, 'pencere', 2*ADET, 'tuş, en yüksek yük', max(yuk))
    if max(yuk) > 20:
        print('İlk pencere ve tuş gecikmesi ÖLÇÜLEMEDİ')
        return
    for ad, dizi in zip(('Enter → PID', 'PID → başlık', 'Enter → başlık', 'x', 'y'),
                        zip(*zaman), strict=True):
        print(ad, 'ms ortanca', median(dizi), 'en kötü', max(dizi))


if __name__ == '__main__':
    with TemporaryDirectory(dir='build', prefix='ilk109-') as td:
        w = Path(td).resolve()
        elf = {}
        for ad in ('echo', 'masaustu'):
            hedef = w/(ad+'.elf')
            derle('build/codegen', Path('test/kullanici')/(ad+'.kem'), hedef, arm=True)
            elf[hedef.name] = hedef.read_bytes()
        for cpu in (1, 4):
            d = w/str(cpu)
            d.mkdir()
            olc(d, elf, cpu)
