"""İki denetleyicide kök/hub depolama ve USB aygıt bileşimleri."""
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import re
import sys
import time

from ag_iki_konuk import hazir
from dalga12_fat import Fat
from dalga12_kahin import Console, boot, wait_for
from surec_imaj import imajlar
from surec_kahin import SurecConsole
from usb_cok_uc import iki_giris
from usb_hub_kahin import envanter, hmp_agaci, kaldir

# Denetleyici, hub derinliği, depoyu kökte tut, birinci ve ikinci aksesuar.
Q='qemu-xhci'
N='nec-usb-xhci'
HUCRELER=(
    (Q,1,False,'usb-ccid','usb-audio'), (N,2,True,'usb-ccid','usb-mouse'),
    (Q,2,True,'usb-tablet','usb-serial'), (N,1,True,'usb-wacom-tablet','usb-audio'),
    (Q,1,False,'usb-mtp','usb-mouse'), (N,2,True,'usb-net','usb-serial'),
    (N,1,False,'usb-tablet','usb-ccid'), (Q,1,False,'usb-wacom-tablet','usb-mtp'),
    (N,1,True,'usb-mouse','usb-serial'), (Q,1,True,'usb-net','usb-audio'),
    (Q,2,False,'usb-mouse','usb-tablet'), (N,2,False,'usb-mouse','usb-tablet'),
)


def hucre(kok,i):
    denetleyici,derinlik,kok_depo,a,b=HUCRELER[i]
    w=hazir(kok,'u'+str(i))
    dort_alt = derinlik==2 and not kok_depo
    usb,nvme,sata=imajlar(w,{},hub_acilisi=not kok_depo and not dort_alt)
    yol='.'.join(['1']*derinlik)
    ek=['-nic','none'] if dort_alt else []
    bas=time.monotonic()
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
        if dort_alt:
            secim+=f',id=alt{port}'
        ek.extend(['-device',f'{ad},bus=x.0,port={yol}.{port}{secim}'])
    with boot(w,usb[0],nvme,sata,i8042=False,hub_derinligi=derinlik,
              usb_denetleyici=denetleyici,usb_depo_kok=kok_depo,ag_aygitlari=ek,
              seri_baglanti=not kok_depo and not dort_alt,acilis='nvme' if dort_alt else 'usb') as (q,p,ser):
        c=SurecConsole(w,q,p,ser,disk='NVMe') if dort_alt else Console(w,q,p,ser)
        s=ser.read_bytes()
        acilis = b'nvme0p1' if dort_alt else b'usb0p1'
        assert b'ACILIS_BOLUMU /diskler/'+acilis in s,s[-1500:]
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
        # USB'den açılan hücrelerde veri bölümünü, NVMe'den açılanlarda
        # USB'ye takılmış bağımsız bölümün içeriğini konak okuyucusuyla eşle.
        usb_bolumu, usb_yolu = (nvme, '/diskler/usb0p1') if dort_alt else (usb[1], '/ev')
        gercek = Fat(usb_bolumu.read()).get('/merhaba.txt')
        if os.environ.get('KEMGU_USB_MATRIS_BOZ') == 'depo':
            kaldir(c, 'bellek')
        c.run(f'cat {usb_yolu}/merhaba.txt', gercek.rstrip(b'\n') + b'\n')
        c.run(f'cat {usb_yolu}/eksik.txt', b'HATA bulunamadi\n')
        if dort_alt:
            beklenen = {(1,):9, (1,1):9, (1,1,1):3, (1,1,2):8, (1,1,3):3, (1,1,4):3}
            assert envanter(c) == hmp_agaci(q) == beklenen
            kaldir(c,'alt3')
            del beklenen[(1,1,3)]
            assert envanter(c) == hmp_agaci(q) == beklenen
            c.run('cat /diskler/usb0p1/merhaba.txt',gercek.rstrip(b'\n')+b'\n')
            print(f'USB_MATRIS İÇ İÇE {denetleyici}: dört alt aygıt, bir çıkarma, kardeş depo sağlam',flush=True)
        c.shutdown()
    print(f'USB_MATRIS {i} {denetleyici} derinlik={derinlik} kok_depo={int(kok_depo)} {a} {b} {time.monotonic()-bas:.2f} sn',flush=True)


if __name__=='__main__':
    belge = Path("belgeler/KEMGU_OS_USB_Olaylari.md").read_text(encoding="utf-8")
    adet, = re.findall(r"`calistir_x86_usb_matris`[^.]+ (\d+) topoloji çalıştırır", belge)
    if int(adet) != len(HUCRELER) or len(set(HUCRELER)) != len(HUCRELER):
        raise ValueError("USB topoloji sayısı veya benzersizliği değişti")
    secim=os.getenv('KEMGU_USB_HUCRE')
    with ThreadPoolExecutor(max_workers=2) as havuz:
        list(havuz.map(lambda i:hucre(Path(sys.argv[1]).resolve(),i),[int(secim)] if secim is not None else range(len(HUCRELER))))
