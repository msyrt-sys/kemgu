"""Dalga 213'ün bağımsız karşı ucuyla VirtIO bildirimlerini ve aktarımı denetle."""
import argparse
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, 'tests/aktarim213')
import olc213


def toplu(rx_zil, tx_zil, rx, tx, atilan):
    # RX için NO_NOTIFY nedeniyle sıfır geçerlidir. TX her dolu grubu bildirir.
    return 0 <= rx_zil < rx and 0 < tx_zil < tx and atilan == 0


def aktar(pc, hizli=False):
    adet, kisa = (32, 8) if hizli else (1024, 1000)
    cikti = StringIO()
    try:
        with TemporaryDirectory(dir='build', prefix='h230-') as td, redirect_stdout(cikti):
            v = olc213.kos(Path(td).resolve(), pc, 'virtio-net-pci', adet, kisa)
    finally:
        print(cikti.getvalue(), end='')
    satir, = re.findall(r'^IRQ RXZ TXZ RX TX düşen \[\d+, ([0-9, ]+)\]', cikti.getvalue(), re.M)
    rxz, txz, rx, tx, at = map(int, satir.split(','))
    assert toplu(rxz, txz, rx, tx, at), satir
    for yanlis in [(rx, txz, rx, tx, 0), (rxz, tx, rx, tx, 0),
                   (rxz, 0, rx, tx, 0), (rxz, txz, rx, tx, 1)]:
        assert not toplu(*yanlis), yanlis
    assert set(v) == {'al', 'yaz', 'tur', 'kisa'} and min(v.values()) > 0
    print('AG230 TOPLU OK', adet*16384, 'bayt/yön', kisa, 'kısa bağ, 4 bozma')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    p = argparse.ArgumentParser()
    p.add_argument('--pc', type=Path, default=Path('build/onbellek197_pc'))
    p.add_argument('--hizli', action='store_true')
    a = p.parse_args()
    aktar(a.pc, a.hizli)
