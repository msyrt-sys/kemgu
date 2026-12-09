"""Dalga 27 kabuk dili kapıları, QMP klavye ve seri çıktı."""
from pathlib import Path
import sys

from boru_kahin import BoruConsole
from dalga12_kahin import boot
from surec_imaj import imajlar
from uefi_kabuk_kahin import keys


class Console(BoruConsole):
    def input(self, text):
        ozel = {'$': ('4', 'alt_r'), '(': ('8', 'shift'), ')': ('9', 'shift'),
                '+': ('4', 'shift'), '*': ('minus', None), '=': ('0', 'shift'),
                '-': ('equal', None), '>': ('less', 'shift'), '<': ('less', None),
                '|': ('less', 'alt_r'), '&': ('6', 'shift')}
        for c in text + '\n':
            if c in ozel:
                self.vurus(*ozel[c])
            else:
                k, shift = keys(c)
                self.vurus(k, 'shift' if shift else None)


def ikame(c):
    c.run('echo $(pwd)', b'/ev\n')
    c.run('echo $(echo $((2+3*4)))', b'14\n')
    c.run('ayarla A=5')
    c.run('echo $((($A+1)*2))', b'12\n')
    c.run('yaz /ev/oku.txt bayt')
    c.run('echo $(cat /ev/oku.txt)', b'bayt\n')
    c.run('echo $(echo ici) > /ev/ikame.txt')
    c.run('cat /ev/ikame.txt', b'ici\n')
    c.run('echo $((1/0))', b'HATA sifira bolme\n')
    c.run('echo $(pwd', b'HATA ikame kapanis parantezi eksik\n')
    c.run('echo $(cd /)$A', b'5\n')
    c.run('pwd', b'/ev\n')


def main(w, senaryo):
    programlar = {'echo.elf': (w/'echo.elf').read_bytes()}
    usb, nvme, sata = imajlar(w, programlar)
    with boot(w, usb[0], nvme, sata, ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = Console(w, q, p, seri)
        {'ikame': ikame}[senaryo](c)
        c.shutdown()
    print(f'QEMU kabuk {senaryo} OK')


if __name__ == '__main__':
    main(Path(sys.argv[1]).resolve(), sys.argv[2])
