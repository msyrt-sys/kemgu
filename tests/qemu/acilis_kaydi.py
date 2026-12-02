"""Altı açılışta dört eski günlüğün dönüşü, büyütülmüş USB ve temiz FAT kopyaları."""
from hashlib import sha256
from pathlib import Path
import sys

from dalga12_fat import Fat
from dalga12_kahin import Console, boot, fsck
from surec_imaj import imajlar


def icerik(fat,yol):
    # VFAT 8.3 küçük harf bitlerini taşır. Okuyucu kısa adları ham gösterir.
    dal=fat.root
    for ad in yol.split('/'):
        adlar=fat.directory(dal)
        asil=next(k for k in adlar if k.casefold()==ad)
        dal,boy,dizin=adlar[asil]
    assert not dizin
    return fat.chain(dal)[:boy]


def kos(w):
    usb,nvme,sata=imajlar(w,{})
    with usb[0].disk.open('r+b') as f:
        f.truncate(2*1024**3)
    esp=sha256(usb[0].read()).digest()
    gecmis=[]
    for i in range(6):
        with boot(w,usb[0],nvme,sata) as (q,p,ser):
            c=Console(w,q,p,ser)
            acilis=icerik(Fat(usb[1].read()),'kayit/acilis.txt')
            assert b'LOG dusen_satir' in acilis and b'ACILIS_BOLUMU' in acilis
            damga=f'tur{i+1}sonu'
            c.run('echo '+damga,damga.encode()+b'\n')
            c.shutdown()
        fat=Fat(usb[1].read())
        guncel=icerik(fat,'kayit/acilis.txt')
        assert b'KABUK_HAZIR' in guncel and len(guncel)>len(acilis)
        assert damga.encode() in guncel
        for sira,eski in enumerate(reversed(gecmis[-4:]),1):
            assert icerik(fat,f'kayit/acilis.{sira}.txt')==eski, (i,sira)
        gecmis.append(guncel)
        assert sha256(usb[0].read()).digest()==esp
        fsck(w,usb[1],f'kayit{i}')
        fat.verify_info()
        print(f'ACILIS_KAYDI tur={i+1} boy={len(guncel)} USB=2GiB',flush=True)


if __name__=='__main__':
    kos(Path(sys.argv[1]).resolve())
