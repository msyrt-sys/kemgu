"""Tek vCPU TCG. Dalga 207'nin pencereleri, 227'nin SSH ve TLS kayıtları."""
import argparse
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, 'tests/ag227')
import olc227

D = Path(__file__).resolve().parent
PC = Path('build/onbellek197_pc')
ADET = dict(arp_y=128, arp_a=128, udp_y=32, udp_a=32, tcp_y=32, tcp_a=32)


def pencere(arm, dosya, adet):
    with TemporaryDirectory(dir='build', prefix='ag230-') as td:
        return olc227.kos(Path(td).resolve(), PC, arm, olc227.OKU(D/dosya), adet)


def olc(arm):
    return pencere(arm, 'olc.kem.in', ADET)


def yuva(arm):
    return pencere(arm, 'yuva.kem.in', dict(kopyali=256, yerinde=256))


def bol(arm):
    return pencere(arm, 'bol.kem.in', dict(birlesik=64, ayrik=64))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    p = argparse.ArgumentParser()
    p.add_argument('--yuva', action='store_true')
    p.add_argument('--kayit', action='store_true')
    p.add_argument('--bol', action='store_true')
    p.add_argument('--eslik', action='store_true')
    a = p.parse_args()
    for arm in (True, False):
        if a.eslik:
            import eslik
            with TemporaryDirectory(dir='build', prefix='eslik230-') as td:
                v = olc227.kos(Path(td).resolve(), PC, arm, eslik.konuk(),
                               dict(baslik=eslik.ADET, eslik=eslik.ADET), sure=120)
                assert set(v) == {'baslik', 'eslik'} and min(v.values()) > 0
        if not a.yuva and not a.bol and not a.eslik:
            olc(arm)
        if a.yuva:
            yuva(arm)
        if a.bol:
            bol(arm)
        if a.kayit:
            olc227.mikro(arm, PC)
