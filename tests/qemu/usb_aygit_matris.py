"""İki denetleyici, kök/hub depolama ve on USB aygıt bileşimi."""
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import re
import sys
import time

from ag_iki_konuk import hazir
from dalga12_kahin import Console, boot, wait_for
from surec_imaj import imajlar
from usb_cok_uc import iki_giris

# Denetleyici, hub derinliği, depoyu kökte tut, birinci ve ikinci aksesuar.
Q='qemu-xhci'
N='nec-usb-xhci'
HUCRELER=(
    (Q,1,False,'usb-ccid','usb-audio'), (N,2,True,'usb-ccid','usb-mouse'),
    (Q,2,True,'usb-tablet','usb-serial'), (N,1,True,'usb-wacom-tablet','usb-audio'),
    (Q,1,False,'usb-mtp','usb-mouse'), (N,2,True,'usb-net','usb-serial'),
    (N,1,False,'usb-tablet','usb-ccid'), (Q,1,False,'usb-wacom-tablet','usb-mtp'),
    (N,1,True,'usb-mouse','usb-serial'), (Q,1,True,'usb-net','usb-audio'),
)


def hucre(kok,i):
    denetleyici,derinlik,kok_depo,a,b=HUCRELER[i]
    w=hazir(kok,'u'+str(i))
    usb,nvme,sata=imajlar(w,{},hub_acilisi=not kok_depo)
    yol='.'.join(['1']*derinlik)
    ek=[];bas=time.monotonic()
    for port,ad in enumerate((a,b),3):
        secim=''
        if ad=='usb-audio':
            ek.extend(['-audiodev','none,id=sessiz'])
            secim=',audiodev=sessiz'
        elif ad=='usb-mtp':
            dizin=w/'mtp'
            dizin.mkdir(exist_ok=True)
            secim=f',rootdir={dizin},readonly=on'
        elif ad=='usb-serial':
            ek.extend(['-chardev','null,id=bos'])
            secim=',chardev=bos,always-plugged=on'
        elif ad=='usb-net':
            ek.extend(['-netdev','hubport,id=yalniz,hubid=21'])
            secim=',netdev=yalniz'
        ek.extend(['-device',f'{ad},bus=x.0,port={yol}.{port}{secim}'])
    with boot(w,usb[0],nvme,sata,i8042=False,hub_derinligi=derinlik,
              usb_denetleyici=denetleyici,usb_depo_kok=kok_depo,ag_aygitlari=ek) as (q,p,ser):
        c=Console(w,q,p,ser)
        s=ser.read_bytes()
        assert b'ACILIS_BOLUMU /diskler/usb0p1' in s,s[-1500:]
        assert not re.search(rb'^(?:XHCI_YABANCI_OLAY|KABUK HATA.*(?:USB|xhci))',s,re.M),s[-1500:]
        if 'usb-ccid' in (a,b):
            iki_giris(c)
        # i8042 kapalıdır. Her HMP tuşunun ardından çekirdeğin HID rapor sayacı ilerler.
        def rapor_sayisi():
            return int.from_bytes(c.mem(c.symbols['kl_rapor_sayisi'],8),'little')
        for key in ('p','w','d','ret'):
            once=rapor_sayisi()
            q.call('human-monitor-command',{'command-line':f'sendkey {key} 30'})
            wait_for(p,lambda:rapor_sayisi()>=once+2)
        wait_for(p,lambda:b'\n/ev\nKABUK_HAZIR\n' in ser.read_bytes())
        c.expected+=b'/ev\nKABUK_HAZIR\n'
        c.shutdown()
    print(f'USB_MATRIS {i} {denetleyici} derinlik={derinlik} kok_depo={int(kok_depo)} {a} {b} {time.monotonic()-bas:.2f} sn',flush=True)


if __name__=='__main__':
    secim=os.getenv('KEMGU_USB_HUCRE')
    with ThreadPoolExecutor(max_workers=2) as havuz:
        list(havuz.map(lambda i:hucre(Path(sys.argv[1]).resolve(),i),[int(secim)] if secim is not None else range(len(HUCRELER))))
