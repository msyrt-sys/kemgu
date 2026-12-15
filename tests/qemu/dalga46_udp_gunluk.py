"""UDP günlüklerine loopback QEMU kâhini."""
from pathlib import Path
import socket
import sys
from dalga12_imaj import ESP, DATA, gpt
from dalga12_kahin import Console, boot
from surec_imaj import imajlar
from uefi_imaj import hazirla_uefi

w=Path(sys.argv[1]).resolve()
for kip in ('var','kapali','ag_yok','bozuk'):
    calisma=w/kip
    calisma.mkdir(exist_ok=True)
    with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as alici:
        alici.bind(('127.0.0.1',0))
        port=alici.getsockname()[1]
        usb,nvme,sata=imajlar(calisma,{}) if (calisma/'k.elf').exists() else (None,None,None)
        if usb is None:
            (calisma/'k.elf').symlink_to(w/'k.elf')
            (calisma/'esp').symlink_to(w/'esp',target_is_directory=True)
            usb,nvme,sata=imajlar(calisma,{})
        ayar=None if kip=='kapali' else f'ag_log=10.0.2.2:{port}\r\n'.encode()
        if kip=='bozuk':
            ayar=b'ag_log=10.0.2.2:65536\n'
        imaj=calisma/'ayarli.img'
        hazirla_uefi(imaj,w/'esp/EFI/BOOT/BOOTX64.EFI',w/'k.elf',tani_ayar=ayar)
        usb=gpt(calisma/'ag-log-usb.img',[(imaj,2048,ESP),(usb[1].disk,usb[1].start,DATA)])
        aygitlar=('-nic','none') if kip=='ag_yok' else ('-netdev','user,id=n0','-device','e1000e,netdev=n0')
        with boot(calisma,usb[0],nvme,sata,ag_aygitlari=aygitlar) as (q,p,seri):
            c=Console(calisma,q,p,seri)
            if kip=='var':
                alici.settimeout(12)
                satirlar=[]
                while b'ACILIS_TSC devir 0\n' not in satirlar:
                    satir,es=alici.recvfrom(1024)
                    assert es[0]=='127.0.0.1' and satir.endswith(b'\n')
                    satirlar.append(satir)
                assert len(satirlar)==len(set(satirlar))
            else:
                alici.settimeout(.6)
                try:
                    raise AssertionError(alici.recvfrom(1024))
                except TimeoutError:
                    pass
            c.shutdown()
    print('UDP GUNLUK',kip,flush=True)
