"""Tek vCPU TCG. Dalga 207'nin pencereleri, 227'nin SSH ve TLS kayıtları."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, 'tests/ag227')
import olc227

D = Path(__file__).resolve().parent
PC = Path('build/onbellek197_pc')
ADET = dict(arp_y=128, arp_a=128, udp_y=32, udp_a=32, tcp_y=32, tcp_a=32)


def olc(arm):
    with TemporaryDirectory(dir='build', prefix='ag230-') as td:
        return olc227.kos(Path(td).resolve(), PC, arm, olc227.OKU(D/'olc.kem.in'), ADET)


def yuva(arm):
    with TemporaryDirectory(dir='build', prefix='yuva230-') as td:
        return olc227.kos(Path(td).resolve(), PC, arm, olc227.OKU(D/'yuva.kem.in'),
                          dict(kopyali=256, yerinde=256))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    for arm in (True, False):
        if '--yuva' in sys.argv:
            yuva(arm)
            continue
        olc(arm)
        if '--kayit' in sys.argv:
            olc227.mikro(arm, PC)
