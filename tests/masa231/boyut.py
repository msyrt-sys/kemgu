"""Ölçüm kodu eklenmemiş iki masaüstü ELF dosyasının tamamını sınırla."""
from pathlib import Path
from tempfile import TemporaryDirectory

from olc231 import boyut, olc


def denetle():
    with TemporaryDirectory(dir='build', prefix='boy231-') as td:
        for mim in ('arm64', 'x86_64'):
            elf = Path(td).resolve() / (mim + '.elf')
            olc.m.derle('build/codegen', olc.KAYNAK, elf, arm=mim == 'arm64')
            n = elf.stat().st_size
            if not boyut(n):
                raise AssertionError((mim, n))
            print('MASA231 üretim ELF', mim, n)


if __name__ == '__main__':
    denetle()
