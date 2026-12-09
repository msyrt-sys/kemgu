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
                '-': ('equal', None), '?': ('minus', 'shift'), '>': ('less', 'shift'), '<': ('less', None),
                '|': ('less', 'alt_r'), '&': ('6', 'shift')}
        for c in text + '\n':
            if c in ozel:
                self.vurus(*ozel[c])
            else:
                k, shift = keys(c)
                self.vurus(k, 'shift' if shift else None)


def ikame(c):
    c.run('echo $(pwd)', b'/ev\n')
    c.run('echo $(   echo Ağaç   )', 'Ağaç\n'.encode())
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


def islev(c):
    c.run('ayarla A=dis')
    c.run('calistir -e /ev/bin/yerel.ks son', b'ic-bir\nic-bir\ndis-son\n')
    c.run('echo $A', b'dis\n')
    c.run('yerel A=yok', b'HATA yerel yalniz islev icinde\n')
    c.run('calistir -e /ev/bin/bozuk.ks', b'HATA betik son eksik\n')
    c.run('calistir -e /ev/bin/yine.ks', b'HATA betik islev adi yinelendi\n')
    c.run('calistir -e /ev/bin/dongu.ks', b'HATA islev derinlik siniri\n')


def zincir(c):
    c.run('echo bas && echo son', b'bas\nson\n')
    c.run('cat /ev/yok && echo hata || echo yedek', b'yedek\n')
    c.run('echo ilk || echo atla && echo sonra', b'ilk\nsonra\n')
    c.run('echo $(echo ic && echo ikinci)', b'ic\nikinci\n')
    c.run('echo uygulanmaz &&', b'HATA eksik zincir komutu\n')
    c.run('echo $?', b'1\n')
    c.run('calistir -e /ev/bin/burada.ks', b'ilk\n  iki && uc\n$AD\ndevam\n')
    c.run('calistir -e /ev/bin/eksik.ks', b'HATA burada belge sonu eksik\n')


def main(w, senaryo):
    programlar = {'echo.elf': (w/'echo.elf').read_bytes()}
    if senaryo == 'islev':
        programlar.update({
            'yerel.ks': b'islev selam {\n yerel A=ic\n echo $A-$1\n}\n'
                        b'islev cagir {\n selam $1\n}\n'
                        b'cagir bir\nselam bir\necho $A-$1\n',
            'bozuk.ks': b'echo yan-etki\nislev acik {\n echo ulasilmaz\n',
            'yine.ks': b'echo yan-etki\nislev x {\n}\nislev x {\n}\n',
            'dongu.ks': b'islev don {\n don\n}\ndon\n',
        })
    if senaryo == 'zincir':
        programlar.update({
            'kedi.elf': (w/'kedi.elf').read_bytes(),
            'burada.ks': b'kedi <<SON\nilk\n  iki && uc\n$AD\nSON\nkedi <<BOS\nBOS\necho devam\n',
            'eksik.ks': b'echo ulasilmaz\nkedi <<SON\nveri\n',
        })
    usb, nvme, sata = imajlar(w, programlar)
    with boot(w, usb[0], nvme, sata, ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = Console(w, q, p, seri)
        {'ikame': ikame, 'islev': islev, 'zincir': zincir}[senaryo](c)
        c.shutdown()
    print(f'QEMU kabuk {senaryo} OK')


if __name__ == '__main__':
    main(Path(sys.argv[1]).resolve(), sys.argv[2])
