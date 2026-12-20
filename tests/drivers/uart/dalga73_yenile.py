"""Tasarım kâhini. Canlı bir kabuk komutu veya ağ istemcisi değildir."""
from hashlib import sha256
import os
from pathlib import Path
import struct
import sys
from tempfile import TemporaryDirectory

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

sys.path[:0] = ['tools/g6', 'tests/qemu']
from dalga12_fat import Fat
from ramdisk import olustur, paket


def gizli_var(ham):
    fat = Fat(ham)
    fat.verify_info()
    return any(ad.casefold() == 'gizli' for ad in fat.directory(fat.root))


def aday(ilk, acik, rd, mesgul):
    if mesgul or not 648 <= len(rd) <= (16 << 20)-4096+128:
        return ilk
    try:
        acik.verify(rd[64:128], rd[:64])
    except InvalidSignature:
        return ilk
    ad, v, cpu, ayr, surum, n, ozet = struct.unpack('<8sHHIQQ32s', rd[:64])
    boy, = struct.unpack_from('<Q', rd, 128)
    if ((ad, v, cpu, ayr) != (b'KEMRAM1\0', 1, 62, 0) or not ilk[0] < surum < 2**63
            or n != len(rd)-128 or sha256(rd[128:]).digest() != ozet
            or not n-8 <= boy <= 128 << 20 or boy % 512):
        return ilk
    ham = rd[136:].ljust(boy, b'\0')
    if ham[510:512] != b'\x55\xaa':
        return ilk
    try:
        if gizli_var(ilk[1]) or gizli_var(ham):
            return ilk
    except (AssertionError, IndexError, ValueError, struct.error):
        return ilk
    return surum, ham


def dene(w):
    anahtar = w/'test.key'
    anahtar.write_bytes(os.urandom(32))
    acik = Ed25519PrivateKey.from_private_bytes(anahtar.read_bytes()).public_key()
    dizin = w/'ram'
    dizin.mkdir()
    (dizin/'surum').write_bytes(b'yeni')
    ilk = (3, olustur(dizin))
    (dizin/'surum').write_bytes(b'ikinci')
    rd = paket(dizin, anahtar, 4)
    for bozuk in (rd[:127], rd[:64]+bytes(64)+rd[128:], rd[:-1]+bytes([rd[-1]^1]),
                  paket(dizin, anahtar, 2), paket(dizin, anahtar, 3)):
        assert aday(ilk, acik, bozuk, False) is ilk
    baska = Ed25519PrivateKey.generate().public_key()
    assert aday(ilk, baska, rd, False) is ilk
    assert aday(ilk, acik, rd, True) is ilk
    yeni = aday(ilk, acik, rd, False)
    assert yeni[0] == 4 and Fat(yeni[1]).get('SURUM') == b'ikinci'
    assert aday(yeni, acik, rd, False) is yeni
    sonraki = paket(dizin, anahtar, 5)
    (dizin/'gizli').mkdir()
    etkin = (4, olustur(dizin))
    assert aday(etkin, acik, sonraki, False) is etkin
    assert aday(yeni, acik, paket(dizin, anahtar, 5), False) is yeni
    print('RAM yenile tasarım kâhini OK')


if __name__ == '__main__':
    with TemporaryDirectory(dir='build') as yer:
        dene(Path(yer))
