"""UEFI önyükleme aygıtı yanında başka bir işletim sisteminin ESP'si."""
from hashlib import sha256
from pathlib import Path
import sys

from dalga12_fat import Fat
from dalga12_imaj import ESP, gpt
from dalga12_kahin import boot, Console, sha
from surec_imaj import imajlar
from acilis_kaydi import icerik


def kos(w):
    usb,_,sata=imajlar(w,{})
    nvme,=gpt(w/'yabanci-nvme.img',[(w/'surec-boot.img',2048,ESP)])
    diger={p.disk:sha(p.disk) for p in (nvme,sata)}
    esp=sha256(usb[0].read()).digest()
    for durum in ('usb','iki-yabanci','tek-yabanci'):
        bozuk=durum!='usb'
        with boot(w,usb[0],nvme,sata,yalniz_firmware_diski=bozuk,
                  firmware_yaninda_disk=bozuk,sata_takili=durum!='tek-yabanci') as (q,p,ser):
            c=Console(w,q,p,ser,disk=None if bozuk else 'USB')
            msg=ser.read_bytes()
            if bozuk:
                assert b'UYARI acilis bolumu belirsiz' in msg and b'ACILIS_BOLUMU /diskler/' not in msg
                c.run('pwd',b'/\n')
                c.run('yaz /ev/iz.txt yasak',b'HATA kok bulunamadi; /diskler kullanin\n')
            else:
                assert b'ACILIS_BOLUMU /diskler/usb0p1' in msg
                c.run('pwd',b'/ev\n')
                c.run('yaz /ev/kim.txt USB')
                c.run('sync')
                assert icerik(Fat(usb[1].read()),'kim.txt')==b'USB'
            c.shutdown()
        assert all(sha(p)==h for p,h in diger.items())
        assert sha256(usb[0].read()).digest()==esp
        print('COK_DISK',durum,'NVMe ESP ve SATA SHA256 aynı',flush=True)


if __name__=='__main__':
    kos(Path(sys.argv[1]).resolve())
