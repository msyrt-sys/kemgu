"""Dışa aktarılan ortamı ELF başlangıç yığını ve torun süreçte sınar."""
import os
from pathlib import Path
import subprocess
import sys

from boru_kahin import BoruConsole
from dalga12_kahin import boot
from surec_imaj import imajlar


def main(w):
    exe = w / 'ortamden.elf'
    subprocess.run([sys.executable, 'tests/qemu/surec_elf.py', exe, '--derleyici',
                    os.environ['SUREC_KAHIN_DERLEYICI'], '--kaynak',
                    'test/kullanici/ortamden.kem'], check=True)
    usb, nvme, sata = imajlar(w, {'ortamden.elf': exe.read_bytes()})
    with boot(w, usb[0], nvme, sata, ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)
        c.run('ayarla GIZLI=yerel')
        c.run('calistir /diskler/usb0p2/bin/ortamden.elf', b'[ortamden.elf pid=1 cikis=0]\n')
        c.run('dışa AD=Ağaç İş')
        c.run('disa BOS=')
        c.run('disa 3AD=yanlis', b'HATA disa AD=deger\n')
        c.run('ortam', 'GIZLI=yerel\nAD=Ağaç İş\nBOS=\n'.encode())
        veri = 'AD=Ağaç İş\nBOS=\n'.encode()
        c.run('calistir /diskler/usb0p2/bin/ortamden.elf iki',
              veri * 2 + b'[ortamden.elf pid=2 cikis=0]\n')
        c.run('ayarla AD=yenilendi')
        c.run('calistir /diskler/usb0p2/bin/ortamden.elf',
              b'AD=yenilendi\nBOS=\n[ortamden.elf pid=4 cikis=0]\n')
        c.shutdown()
    print('ORTAM DONGUSU OK')


if __name__ == '__main__':
    main(Path(sys.argv[1]).resolve())
