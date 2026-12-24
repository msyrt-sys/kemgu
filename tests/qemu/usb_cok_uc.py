"""Aynı hub arkasında CCID, USB ses, önyükleme diski ve klavye."""
from pathlib import Path
import sys

from dalga12_kahin import Console, boot
from surec_imaj import imajlar
from fat_yazici import MERHABA
from pci16_kahin import dugumler


def iki_giris(c):
    pci=dugumler(c.q.call('query-pci')[0]['devices'])
    x=next(a for a in pci if a.get('qdev_id')=='x')
    bar=next(r['address'] for r in x['regions'] if r['bar']==0)
    def sayi(a,n):
        return int.from_bytes(c.mem(a,n),'little')
    op=bar+(sayi(bar,4)&255)
    yuvalar=sayi(op+56,4)&255
    dcbaa=sayi(op+48,8)&~63
    boy=64 if sayi(bar+16,4)&4 else 32
    for i in range(1,yuvalar+1):
        ctx=sayi(dcbaa+8*i,8)
        if not ctx:
            continue
        son=sayi(ctx,4)>>27
        giris=[]
        for dci in range(3,son+1,2):
            uc=ctx+dci*boy
            if sayi(uc,4)&7 and (sayi(uc+4,4)>>3)&7 in (6,7):
                giris.append(sayi(uc+8,8)&~63)
        if len(giris)>=2:
            assert len(set(giris))==len(giris),('IN halkaları çakışıyor',i,giris)
            return
    raise AssertionError('QEMU çıkış bağlamında iki etkin IN ucu bulunamadı')


def kos(w):
    usb,nvme,sata=imajlar(w,{},hub_acilisi=True)
    diger=['-audiodev','none,id=sessiz','-device','usb-audio,audiodev=sessiz,bus=x.0,port=1.4',
           '-device','usb-ccid,bus=x.0,port=1.3']
    with boot(w,usb[0],nvme,sata,hub_derinligi=1,i8042=False,ag_aygitlari=diger,seri_baglanti=True) as (q,p,ser):
        c=Console(w,q,p,ser)
        kayit=ser.read_bytes()
        assert b'ACILIS_BOLUMU /diskler/usb0p1' in kayit,kayit[-1300:]
        donanim=q.call('human-monitor-command',{'command-line':'info usb'})
        assert 'CCID' in donanim and 'Audio' in donanim,donanim
        iki_giris(c)
        c.run('cat /merhaba.txt',MERHABA.rstrip(b'\n')+b'\n')
        c.shutdown()
        print('USB bileşik kapısı: CCID ve ses takılı, USB açılış bölümü ve klavyeden dosya okuma geçti.')


if __name__=='__main__':
    kos(Path(sys.argv[1]).resolve())
