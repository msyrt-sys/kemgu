"""Sayfalayıcıyı konak satır dilimleri ve QMP tuşlarıyla doğrula."""
import os
from pathlib import Path
import subprocess
import sys

from boru_kahin import BoruConsole
from dalga12_kahin import boot, wait_for
from surec_imaj import imajlar

def main(w):
    elf = w/'daha.elf'
    subprocess.run([sys.executable, 'tests/qemu/surec_elf.py', elf, '--derleyici',
                    os.environ['SUREC_KAHIN_DERLEYICI'], '--kaynak',
                    'test/kullanici/daha.kem'], check=True)
    lines = [f'{i:02d} Ağaç\n'.encode() for i in range(44)] + [b'44 hedef']
    usb, nvme, sata = imajlar(w, {'daha.elf': elf.read_bytes(), 'gunluk.txt': b''.join(lines)})
    with boot(w, usb[0], nvme, sata, ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)
        c.run('cd /diskler/usb0p2/bin')
        c.run('yardim daha',
              'daha dosya metni sayfalar. Boşluk ileri, b geri, / arama, n sonraki eşleşme, q çıkış.\n'.encode())
        c.run('calistir daha.elf yok.txt', b'daha dosya bulunamadi\n[daha.elf pid=1 cikis=1]\n')
        konum = len(c.output())
        c.input('calistir daha.elf gunluk.txt')

        def deter(veri):
            nonlocal konum
            def es():
                sonuc = c.output()[konum:]
                assert veri.startswith(sonuc), (veri, sonuc)
                return sonuc == veri
            wait_for(p, es)
            konum += len(veri)

        def sayfa(no):
            bek = b''.join(lines[no*20:(no+1)*20])
            if not bek.endswith(b'\n'):
                bek += b'\n'
            return bek+f'daha {no+1}/3\n'.encode()

        deter(sayfa(0))
        c.vurus('spc')
        deter(sayfa(1))
        c.vurus('b')
        deter(sayfa(0))
        c.vurus('7', 'shift')
        deter(b'ara:\n')
        c.input('hedef')
        deter(sayfa(2))
        c.vurus('n')
        deter(b'daha bulunamadi\n')
        c.vurus('q')
        deter(b'[daha.elf pid=2 cikis=0]\nKABUK_HAZIR\n')
        c.expected = c.output()
        c.shutdown()
    print('DAHA QMP: ileri, geri, arama, son sayfa ve çıkış')


if __name__ == '__main__':
    main(Path(sys.argv[1]).resolve())
