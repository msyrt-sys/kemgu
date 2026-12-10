"""Ondalık sonuçları Python Decimal ile, biçim çıktısını seri ve disk baytlarıyla ölç."""

from decimal import Context, Decimal, ROUND_HALF_UP, localcontext
import os
from pathlib import Path
import re
import sys

from dalga12_fat import Fat
from dalga12_kahin import boot
from surec_elf import derle
from surec_imaj import imajlar
from surec_kahin import SurecConsole
from uefi_kabuk_kahin import keys


class BicimConsole(SurecConsole):
    def input(self, metin):
        tus = {
            '+': ('4', 'shift'), '$': ('4', 'alt_r'), '%': ('5', 'shift'),
            '-': ('equal', None), '(': ('8', 'shift'), ')': ('9', 'shift'),
            '*': ('minus', None), '"': ('grave_accent', None), '\\': ('minus', 'alt_r'),
            '?': ('minus', 'shift'),
            '>': ('less', 'shift'),
        }
        for c in metin + '\n':
            if c in tus:
                self.vurus(*tus[c])
            else:
                k, shift = keys(c)
                self.vurus(k, 'shift' if shift else None)


def program(c, ad, komut, sonuc, cikis=0):
    pid = c.sayi('kxs_pid_son') + 1
    c.run(komut, sonuc + f'[{ad}.elf pid={pid} cikis={cikis}]\n'.encode())


def kayan(c):
    with localcontext(Context(prec=9, rounding=ROUND_HALF_UP)):
        ornekler = (
            ('(1.25+2.5)*2', (Decimal('1.25')+Decimal('2.5'))*2),
            ('1/3', Decimal(1)/3),
            ('(1e25+1e25)/4e10', (Decimal('1e25')+Decimal('1e25'))/Decimal('4e10')),
            ('1e-9+2e-9', Decimal('1e-9')+Decimal('2e-9')),
        )
    for ifade, deger in ornekler:
        pid = c.sayi('kxs_pid_son') + 1

        def sonuc(b):
            m = re.fullmatch(rb'([0-9.e-]+)\n\[hesap\.elf pid=(\d+) cikis=0\]\n', b)
            assert m and int(m[2]) == pid and Decimal(m[1].decode()) == deger, (ifade, deger, b)

        c.run('hesap --kayan ' + ifade, sonuc)
    c.run('echo $(hesap --kayan 1/8)', f'{Decimal(1)/8}\n'.encode())
    program(c, 'hesap', 'hesap --kayan 1/0', b'HATA sifira bolme\n', 2)
    program(c, 'hesap', 'hesap --kayan 1e99*10', b'HATA kayan aralik\n', 2)


def bicim(c):
    tutar = Decimal('3.256').quantize(Decimal('.01'), rounding=ROUND_HALF_UP)
    beklenen = f'iki  soz {-7:05d} {tutar}%\n'.encode()
    program(c, 'bicimle', r'bicimle --metin "%s %05d %.2f%%\n" "iki  soz" -7 3.256', beklenen)
    c.run(r'echo $(bicimle --metin %s:%d yan -7)', b'yan:-7\n')
    c.run('bagla --yazilabilir usb0p2')
    c.run(r'bicimle --metin %s:%04d\n yan -7 > /ev/bicim-sonuc.txt')
    c.run('cat /ev/bicim-sonuc.txt', f'yan:{-7:04d}\n'.encode())
    program(c, 'bicimle', 'bicimle --metin %q yan', b'HATA bicimle bicim dizgesi\n', 2)
    program(c, 'bicimle', 'bicimle --metin %s', b'HATA bicimle arguman sayisi\n', 2)
    program(c, 'bicimle', 'bicimle --metin "acik', b'HATA bicimle tirnak kapanisi\n', 2)
    c.run('echo $?', b'2\n')


def kos(w):
    derleyici = Path(os.environ.get('SUREC_KAHIN_DERLEYICI', 'build/kemgu'))
    programlar = {}
    for ad in ('hesap', 'bicimle'):
        elf = w / (ad + '.elf')
        derle(derleyici, Path('test/kullanici') / (ad + '.kem'), elf)
        programlar[elf.name] = elf.read_bytes()
    usb, nvme, sata = imajlar(w, programlar)
    with boot(w, usb[0], nvme, sata, klavye='ps2', ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = BicimConsole(w, q, p, seri)
        kayan(c)
        bicim(c)
        c.run('sync')
        c.shutdown()
    assert Fat(usb[1].read()).get('/bicim-sonuc.txt') == f'yan:{-7:04d}\n'.encode()
    print('BICIM OK Decimal aritmetiği, yuvarlama, tırnak, ikame ve disk baytları', flush=True)


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
