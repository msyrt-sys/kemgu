"""CSV alanlarını, hizalamayı ve sıralamayı Python csv ile karşılaştır."""
import csv
import io
import os
from pathlib import Path
import subprocess
import sys

from boru_kahin import BoruConsole
from dalga12_kahin import boot
from surec_imaj import imajlar

CSV = 'ad,yer,not\r\nAğaç,Zonguldak,"bazı, alan"\r\nİş,Ankara,"bir\nikincisi"\r\nx,Ankara,"a""b"\r\n'


def beklenen(sirala):
    satirlar = list(csv.reader(io.StringIO(CSV)))
    if sirala:
        satirlar[1:] = sorted(satirlar[1:], key=lambda r: r[1])
    satirlar = [[s.replace('\n', '\\n') for s in r] for r in satirlar]
    en = [max(map(len, sutun)) for sutun in zip(*satirlar)]
    return ''.join(' | '.join(s.ljust(en[i]) if i < len(r)-1 else s
                              for i, s in enumerate(r))+'\n' for r in satirlar).encode()


def main(w):
    elf = w/'tablo.elf'
    subprocess.run([sys.executable, 'tests/qemu/surec_elf.py', elf, '--derleyici',
                    os.environ['SUREC_KAHIN_DERLEYICI'], '--kaynak',
                    'test/kullanici/tablo.kem'], check=True)
    usb, nvme, sata = imajlar(w, {'tablo.elf': elf.read_bytes(), 'veri.csv': CSV.encode(),
                                  'bozuk.csv': b'a,b\r\nx,"acik'})
    with boot(w, usb[0], nvme, sata, ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)
        c.run('cd /diskler/usb0p2/bin')
        c.run('calistir tablo.elf veri.csv', beklenen(False)+b'[tablo.elf pid=1 cikis=0]\n')
        c.run('calistir tablo.elf veri.csv --sirala 2', beklenen(True)+b'[tablo.elf pid=2 cikis=0]\n')
        c.run('calistir tablo.elf veri.csv --sirala 4', b'tablo gecersiz sutun\n[tablo.elf pid=3 cikis=2]\n')
        c.run('calistir tablo.elf bozuk.csv', b'tablo kapanmayan tirnak\n[tablo.elf pid=4 cikis=1]\n')
        c.shutdown()
    print('TABLO: csv.reader, sabit sıralama, UTF-8 boyu, bozuk alan')


if __name__ == '__main__':
    main(Path(sys.argv[1]).resolve())
