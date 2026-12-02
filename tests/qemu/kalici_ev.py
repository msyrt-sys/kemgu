"""Aynı USB'de iki temiz ve bir kirli FAT32 önyüklemesi."""
from hashlib import sha256
from pathlib import Path
import sys

from acilis_kaydi import icerik
from dalga12_fat import Fat
from dalga12_kahin import boot, Console, fsck
from surec_imaj import imajlar


def kos(w):
    usb,nvme,sata=imajlar(w,{})
    for i in range(3):
        if i==1:
            with usb[1].disk.open('r+b') as disk:
                for sektor in (1,7):
                    disk.seek((usb[1].start+sektor)*512+488)
                    disk.write(bytes([255])*4)
        if i==2:
            with usb[1].disk.open('r+b') as disk:
                for sektor in (0,6):
                    adres=(usb[1].start+sektor)*512+65
                    disk.seek(adres)
                    b=disk.read(1)[0]
                    disk.seek(adres)
                    disk.write(bytes([b|1]))
            once=sha256(usb[1].read()).digest()
        with boot(w,usb[0],nvme,sata) as (q,p,ser):
            c=Console(w,q,p,ser)
            c.run('pwd',b'/ev\n')
            if i==0:
                c.run('yaz not.txt Kalici')
            else:
                c.run('cat not.txt',b'Kalici\n')
            if i==2:
                assert b'kirli FAT32; /ev salt okunur' in ser.read_bytes()
                c.run('yaz yabanci.txt yasak',b'HATA bolum salt okunur\n')
            c.shutdown()
        assert icerik(Fat(usb[1].read()),'not.txt')==b'Kalici'
        if i<2:
            fsck(w,usb[1],f'ev{i}')
            Fat(usb[1].read()).verify_info()
        else:
            assert sha256(usb[1].read()).digest()==once
        print(f'KALICI_EV tur={i+1} kirli={int(i==2)}',flush=True)


if __name__=='__main__':
    kos(Path(sys.argv[1]).resolve())
