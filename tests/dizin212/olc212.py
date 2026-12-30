"""Dalga 209'a ek TCG pencereleri. Her mimari kendi ELF simgelerini kullanır."""
from collections import Counter
from pathlib import Path
import struct
import subprocess

from yas115 import Sayac


class DizinSayac(Sayac):
    def __init__(self, w, elf):
        super().__init__(w, elf)
        satir, = [s for s in subprocess.check_output(['nm', elf], text=True).splitlines()
                  if s.endswith('.fsy_sektor_ekle')]
        self.kopya = w/'kopya.bin'
        self.kopya.write_bytes(struct.pack('=QQ', int(satir.split()[0], 16), 0))
        so = w/'kopya.so'
        subprocess.run(['cc', '-O2', '-Wall', '-Werror', '-shared', '-fPIC',
                        Path(__file__).with_name('kopya.c'), '-o', so], check=True)
        self.ek.extend(['-plugin', f'{so},yol={self.kopya}'])

    def bayt(self):
        return struct.unpack('=QQ', self.kopya.read_bytes())[1]

    def bildir(self, ad, n, komut, io, ilk):
        print(ad, n, sum(komut.values()), dict(io), 'kopya', self.bayt()-ilk,
              Counter(komut).most_common(12 if ad=='dizin' else 3), flush=True)
