"""İmzalı KEMRAM1 biçimini EFI'den bağımsız doğrula."""
from hashlib import sha256
import os
from pathlib import Path
import struct
import sys
import tempfile

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

sys.path[:0] = ['tools/g6', 'tests/qemu']
from ramdisk import oku, paket
from dalga12_fat import Fat


def dene(w):
    agac = w/'kaynak'
    (agac/'veri').mkdir(parents=True)
    icerik = bytes(range(256))*17 + bytes(512)
    (agac/'veri/ilk.bin').write_bytes(icerik)
    anahtar = w/'test.key'
    anahtar.write_bytes(os.urandom(32))
    acik = Ed25519PrivateKey.from_private_bytes(anahtar.read_bytes()).public_key()
    imaj = w/'ram.img'
    imaj.write_bytes(oku(agac))
    for kaynak in (agac, imaj):
        rd = paket(kaynak, anahtar, 9)
        acik.verify(rd[64:128], rd[:64])
        assert struct.unpack('<8sHHIQQ32s', rd[:64]) == (
            b'KEMRAM1\0', 1, 62, 0, 9, len(rd)-128, sha256(rd[128:]).digest())
        boy, = struct.unpack_from('<Q', rd, 128)
        assert boy == 64 << 20
        ham = rd[136:].ljust(boy, b'\0')
        if kaynak == imaj:
            assert ham == imaj.read_bytes()
        fat = Fat(ham)
        assert fat.get('/VERI/ILK.BIN') == icerik
        fat.verify_info()
    (agac/'VERI').mkdir()
    for kaynak in (anahtar, agac):
        try:
            oku(kaynak)
        except ValueError:
            continue
        raise AssertionError('Kısa imaj veya ad çakışması kabul edildi')
    print('KEMRAM1 imza, karma, FAT32, ad çakışması ve kısa imaj OK')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory(dir='build') as w:
        dene(Path(w))
