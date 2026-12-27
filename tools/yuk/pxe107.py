"""İmzalanacak x86 RAM diskinin FAT 8.3 kaynak ağacını hazırla."""
from argparse import ArgumentParser
from pathlib import Path
import shutil
import sys

KOK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KOK/'tests/qemu'))
from surec_elf import CODEGEN, derle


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
    (dizin/'BIN/A.KS').write_bytes(b'echo oturum105\n')


if __name__ == '__main__':
    p = ArgumentParser(description=__doc__)
    p.add_argument('dizin', type=Path)
    hazirla(p.parse_args().dizin)
