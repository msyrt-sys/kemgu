"""Önceden bilinen işlem dizisini ve dosya izleme kuyruğunu karşılaştırır."""
from pathlib import Path
import re
import sys

from boru_kahin import BoruConsole
from dalga12_kahin import boot, fsck
from surec_imaj import imajlar


def kos(w):
    usb, nvme, sata = imajlar(w, {'izleyaz.elf': (w/'izleyaz.elf').read_bytes()})
    with boot(w, usb[0], nvme, sata, ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)
        c.run('izle oku', b'HATA dosya izlemesi yok\n')
        c.run('mkdir /ev/olay', b'')
        c.run('mkdir /ev/olay/alt', b'')
        c.run('izle /ev/olay', b'')
        c.run('yaz /ev/olay/ilk.txt bir', b'')
        def cikis(yanit):
            assert re.fullmatch(rb'\[izleyaz\.elf pid=\d+ cikis=0\]\n', yanit), yanit
        c.run('calistir /ev/bin/izleyaz.elf /ev/olay/ilk.txt 1', cikis)
        c.run('mv /ev/olay/ilk.txt /ev/olay/son.txt', b'')
        c.run('sil /ev/olay/son.txt', b'')
        c.run('sil /ev/olay/yok.txt', b'HATA bulunamadi\n')
        c.run('yaz /ev/olay/alt/uzak.txt veri', b'')
        c.run('yaz /ev/baska.txt veri', b'')
        c.run('izle oku', b'OLUSTUR /ev/olay/ilk.txt\nYAZ /ev/olay/ilk.txt\n'
              b'YENIDEN_ADLANDIR /ev/olay/ilk.txt -> /ev/olay/son.txt\nSIL /ev/olay/son.txt\n')
        c.run('izle oku', b'')
        c.run('izle /ev/olay/tek.txt', b'')
        c.run('yaz /ev/olay/tek.txt bas', b'')
        c.run('izle oku', b'OLUSTUR /ev/olay/tek.txt\n')
        c.run('calistir /ev/bin/izleyaz.elf /ev/olay/tek.txt 34', cikis)
        c.run('izle oku', b'YAZ /ev/olay/tek.txt\n' * 32 + b'IZLE KAYIP 2\n')
        c.run('izle -r /ev/olay/tek.txt', b'HATA izle -r dizin gerekli\n')
        c.run('izle -r /ev/olay/yok', b'HATA izle -r dizin gerekli\n')
        c.run('mkdir /ev/olay/alt-kardes', b'')
        c.run('izle -r /ev/olay/alt', b'')
        c.run('mkdir /ev/olay/alt/derin', b'')
        c.run('yaz /ev/olay/alt/derin/iz.txt veri', b'')
        c.run('calistir /ev/bin/izleyaz.elf /ev/olay/alt/derin/iz.txt 1', cikis)
        c.run('yaz /ev/olay/alt-kardes/dis.txt veri', b'')
        c.run('mv /ev/olay/alt/derin/iz.txt /ev/olay/dis.txt', b'')
        c.run('mv /ev/olay/dis.txt /ev/olay/alt/derin/geri.txt', b'')
        c.run('sil /ev/olay/alt/derin/geri.txt', b'')
        c.run('izle oku', b'OLUSTUR /ev/olay/alt/derin\nOLUSTUR /ev/olay/alt/derin/iz.txt\n'
              b'YAZ /ev/olay/alt/derin/iz.txt\n'
              b'YENIDEN_ADLANDIR /ev/olay/alt/derin/iz.txt -> /ev/olay/dis.txt\n'
              b'YENIDEN_ADLANDIR /ev/olay/dis.txt -> /ev/olay/alt/derin/geri.txt\n'
              b'SIL /ev/olay/alt/derin/geri.txt\n')
        c.run('izle -r /ev', b'')
        c.run('yaz /ev/olay/alt/derin/kok.txt veri', b'')
        c.run('izle oku', b'OLUSTUR /ev/olay/alt/derin/kok.txt\n')
        c.run('izle durdur', b'')
        c.run('izle oku', b'HATA dosya izlemesi yok\n')
        c.shutdown()
    fsck(w, usb[1], 'izle')
    print('IZLE OK FIFO, tek dosya, doğrudan ve özyinelemeli izleme, kuyruk taşması')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
