"""Masaüstü üretim nesnesini son ELF ile karşılaştır. Git geçmişi gerekmez."""
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory

sys.path[:0] = ['tests/qemu', 'tools']
import surec_elf as elf

KAYNAK = Path('test/kullanici/masaustu.kem')
TAVAN = 1572864


def boylar(p):
    s = subprocess.check_output(['llvm-nm', '-S', p], text=True)
    return {ad: int(n, 16) for n, ad in re.findall(r'^\w+ (\w+) [tT] (\S+)$', s, re.M)}


def sinir(n):
    if not 0 < n <= TAVAN:
        raise ValueError(f'Masaüstü boyu {n}, sınır {TAVAN}')


def olc(w):
    # surec_elf.derle ile aynı girdiler. Silinmeden önce nesneye de bak.
    p = w/'u.kem'
    yollar = (*elf.ORTAK, elf.KEMGU_TUTAMAC_RT, 'runtime/kullanici/ortak/kem_dosya_parca.kem',
              'runtime/kullanici/x86_64/parcalar/masaustu.kem', KAYNAK)
    p.write_bytes(b'\n'.join(Path(y).read_bytes() for y in yollar))
    o, son = w/'u.o', w/'pc.elf'
    elf.derlemeyi_yurut(elf.CODEGEN, KAYNAK, p, w/'u.ham.ll', w/'u.ll', o, son, elf.BAGLAYICI)
    nesne, imaj = boylar(o), boylar(son)
    for tur, adlar in [('elenen', nesne.keys()-imaj.keys()), ('kalan', imaj.keys())]:
        print(tur, len(adlar), sorted(((nesne[a], a) for a in adlar), reverse=True)[:10])
    sinir(son.stat().st_size)
    print('MASA283', son.stat().st_size, 'kalan', TAVAN-son.stat().st_size)


if __name__ == '__main__':
    with TemporaryDirectory(dir='build', prefix='boy283-') as td:
        if '--sinir' in sys.argv:
            son = Path(td)/'masaustu.elf'
            elf.derle(elf.CODEGEN, KAYNAK, son)
            sinir(son.stat().st_size)
            print('MASA283', son.stat().st_size, 'kalan', TAVAN-son.stat().st_size)
        else:
            olc(Path(td))
