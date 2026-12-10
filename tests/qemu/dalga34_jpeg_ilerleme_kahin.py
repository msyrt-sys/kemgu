"""Pillow ilerlemeli JPEG ölçümü ve KEMGU hata biçiminin tekrarı."""
from io import BytesIO
from pathlib import Path
import re
import sys

from PIL import Image
from dalga12_kahin import boot
from surec_imaj import imajlar
from surec_kahin import SurecConsole


def kaynak():
    im=Image.new('RGB',(67,45))
    im.putdata([((x*13+y*5)%256,(x+y*19)%256,(x*3+y*23)%256)
                for y in range(45) for x in range(67)])
    b=BytesIO()
    im.save(b,format='JPEG',progressive=True,subsampling=2,quality=91)
    veri=b.getvalue()
    with Image.open(BytesIO(veri)) as r:
        assert r.size==(67,45) and r.info['progressive']
        r.load()
    assert b'\xff\xc2' in veri
    tarama=veri.count(b'\xff\xda')
    assert tarama>1
    print(f'Pillow ilerlemeli JPEG: {len(veri)} bayt, {tarama} SOS, 67×45',flush=True)
    return veri


def kos(w):
    u,n,s=imajlar(w,{'goster.elf':(w/'goster.elf').read_bytes()},
                 dosyalar={'ilerle.jpg':kaynak()})
    with boot(w,u[0],n,s,ag_aygitlari=('-nic','none')) as (q,p,seri):
        c=SurecConsole(w,q,p,seri)
        def ret(gelen):
            assert b'HATA JPEG ilerlemeli JPEG\n' in gelen and re.search(rb'cikis=2\]',gelen),gelen
            print(gelen.decode().strip(),flush=True)
        c.run('goster /ev/veri/ilerle.jpg',ret)
        c.shutdown()


if __name__=='__main__':
    kos(Path(sys.argv[1]).resolve())
