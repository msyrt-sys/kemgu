"""Ölçüm kodu eklenmemiş iki masaüstü ELF dosyasının tamamını sınırla."""
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

from olc231 import boyut, olc


def denetle():
    surum = int(re.search(r'version (\d+)', subprocess.check_output(['clang', '--version'], text=True))[1])
    with TemporaryDirectory(dir='build', prefix='boy231-') as td:
        for mim in ('arm64', 'x86_64'):
            elf = Path(td).resolve() / (mim + '.elf')
            olc.m.derle('build/codegen', olc.KAYNAK, elf, arm=mim == 'arm64')
            n = elf.stat().st_size
            # Sınır, dağıtılan ELF'i üreten clang 18 içindir (program önbelleğine sığmalı).
            # Başka sürümün kod boyu bizim denetimimizde değil: %5 pay.
            if not boyut(n if surum == 18 else n*20//21):
                raise AssertionError((mim, n))
            print('MASA231 üretim ELF', mim, n)


if __name__ == '__main__':
    denetle()
