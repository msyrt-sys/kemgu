"""İmzalanacak x86 RAM diskinin FAT 8.3 kaynak ağacını hazırla."""
from argparse import ArgumentParser
from pathlib import Path
import shutil
import struct
import zlib
import sys

KOK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KOK/'tests/qemu'))
from surec_elf import CODEGEN, derle


def desen():
    # Görüntüleyici için dört farklı sütunlu, kayıpsız RGB örneği.
    def parca(ad, veri):
        return struct.pack('>I', len(veri))+ad+veri+struct.pack('>I', zlib.crc32(ad+veri))
    bas = struct.pack('>IIBBBBB', 4, 1, 8, 2, 0, 0, 0)
    satir = bytes.fromhex('00 2050c0 f0b820 a04050 40c080')
    return (b'\x89PNG\r\n\x1a\n'+parca(b'IHDR', bas)+parca(b'IDAT', zlib.compress(satir))
            +parca(b'IEND', b''))


def hazirla(dizin, masa=None, derleyici=CODEGEN):
    dizin.mkdir()
    for ad in ('BIN', 'AYARLAR', 'KEMGU'):
        (dizin/ad).mkdir()
    for ad in ('merhaba', 'sunucu', 'indir'):
        derle(derleyici, Path('test/kullanici')/(ad+'.kem'), dizin/'BIN'/(ad+'.elf'))
    hedef = dizin/'KEMGU/MASAUSTU.ELF'
    if masa is None:
        derle(derleyici, Path('test/kullanici/masaustu.kem'), hedef)
    else:
        shutil.copyfile(masa, hedef)
    (dizin/'AYARLAR/HTTP.KS').write_bytes(b'sunucu http /ram &\n')
    (dizin/'BIN/RENK.PNG').write_bytes(desen())
    (dizin/'BIN/A.KS').write_bytes(b'echo oturum105\n')


if __name__ == '__main__':
    p = ArgumentParser(description=__doc__)
    p.add_argument('dizin', type=Path)
    hazirla(p.parse_args().dizin)
