"""Yalnız yalıtılmış deney için yeni A (PXE) ve B (FAT) dizinleri üret."""
import argparse
import os
from pathlib import Path
import struct
import sys
import zlib

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'gizli'))
import defter_uret


def hazirla(hedef, mib=4):
    if not 1 <= mib <= 13:
        raise ValueError('RAM aktarımı için 1..13 MiB gerekli')
    hedef.mkdir(mode=0o700)
    a = hedef/'ram/gizli'
    b = hedef/'es/gizli'
    a.mkdir(parents=True, mode=0o700)
    b.mkdir(parents=True, mode=0o700)
    cift = hedef/'yeni'
    defter_uret.uret(cift, mib)
    # Her iki başlıkta CRC kapsamındaki ayrılmış alan. Bayt 56 ilk
    # seçimden sonra RAM üzerinde 1 olur. Kalıcı tanık kimliği 12..27.
    for rol, kok in [('A', a), ('B', b)]:
        ad = rol+'.kgd'
        with (cift/ad).open('r+b') as f:
            bas = bytearray(f.read(512))
            bas[48:56] = b'KGRAM73!'
            struct.pack_into('<I', bas, 508, zlib.crc32(bas[:508]))
            f.seek(0)
            f.write(bas)
            f.flush()
            os.fsync(f.fileno())
        (cift/ad).rename(kok/ad)
    cift.rmdir()
    psk = os.urandom(48)
    for kok in (a, b):
        with defter_uret.yeni(kok/'hat.psk') as f:
            f.write(psk)
    return a, b


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('hedef', type=Path, help='Yeni dizin. Yalnız ram alt dizinini imaja verin.')
    p.add_argument('--mib', type=int, default=4)
    a, b = hazirla(**vars(p.parse_args()))
    print('Tek kullanımlık çift hazır.', a, b)
