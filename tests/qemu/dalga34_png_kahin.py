"""PNG çıktısını FAT32'den oku ve Pillow ile piksel piksel sınamadan geçir."""
from io import BytesIO
from pathlib import Path
import sys

from PIL import Image
from ag_arac_kahin import komut
from boru_kahin import BoruConsole
from dalga12_fat import Fat
from dalga12_kahin import boot
from dalga34_resim_kahin import gifler,model
from surec_imaj import imajlar


def kaynaklar():
    im=Image.new('RGBA',(181,103))
    im.putdata([((3*x+5*y)%256, (11*x+y)%256, (x+7*y)%256, (3*x+y)%256)
                for y in range(103) for x in range(181)])
    d={}
    for ad,bicim,resim in (('ham.png','PNG',im),('ham.bmp','BMP',im.convert('RGB'))):
        b=BytesIO()
        resim.save(b,format=bicim)
        d[ad]=b.getvalue()
    d['ham.gif']=gifler()['anim.gif']
    return d


def kos(w):
    beklenen=kaynaklar()
    u,n,s=imajlar(w, {'resim.elf':(w/'resim.elf').read_bytes()},
                 dosyalar={**beklenen,'bozuk.bmp':b'BM'})
    with boot(w,u[0],n,s,ag_aygitlari=('-nic','none')) as (q,p,seri):
        c=BoruConsole(w,q,p,seri)
        komut(c,'bagla --yazilabilir usb0p2')
        for cmd in (
            'resim kaydet png /ev/veri/ham.png /diskler/usb0p2/alpha.png',
            'resim kaydet png /ev/veri/ham.bmp /diskler/usb0p2/bmp.png',
            'resim kaydet png /ev/veri/ham.gif /diskler/usb0p2/gif.png',
        ):
            assert b'cikis=0]' in komut(c,cmd),cmd
        c.expected=c.output()

        def ret(r):
            assert b'HATA' in r and b'cikis=2]' in r,r

        c.run('resim kaydet png /ev/veri/bozuk.bmp /diskler/usb0p2/bozuk.png',ret)
        c.run('resim kaydet bmp /ev/veri/ham.bmp /diskler/usb0p2/git.bmp',ret)
        c.expected=c.output()
        c.shutdown()
    fat=Fat(u[1].read())
    for ad,girdi in (('alpha.png','ham.png'),('bmp.png','ham.bmp'),('gif.png','ham.gif')):
        ham=fat.get('/'+ad)
        with Image.open(BytesIO(ham)) as im:
            assert im.format=='PNG'
            if girdi.endswith('.gif'):
                boy,rgb=model(beklenen[girdi])
                assert im.size==boy and im.convert('RGB').tobytes()==rgb
            else:
                with Image.open(BytesIO(beklenen[girdi])) as es:
                    assert im.size==es.size and im.convert('RGBA').tobytes()==es.convert('RGBA').tobytes()
    assert 'bozuk.png' not in fat.directory(fat.root)
    print('PNG kaydet: Pillow çok bloklu RGBA, BMP, GIF ve bozuk kaynak doğrulandı')


if __name__=='__main__':
    kos(Path(sys.argv[1]).resolve())
