"""UDP ve kabuk günlük düzeyi kâhini."""
from pathlib import Path
import socket
import sys
from dalga12_imaj import DATA,ESP,gpt
from dalga12_kahin import boot,wait_for
from dalga41_kur_qemu import acilis_konsolu,komut
from surec_imaj import imajlar
from uefi_imaj import hazirla_uefi

w=Path(sys.argv[1]).resolve()
usb,nvme,sata=imajlar(w,{})
for duzey in ('bilgi','uyari','hata'):
    with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as alici:
        alici.bind(('127.0.0.1',0))
        port=alici.getsockname()[1]
        efi=w/f'{duzey}.img'
        hazirla_uefi(efi,w/'esp/EFI/BOOT/BOOTX64.EFI',w/'k.elf',
                     tani_ayar=f'ag_log_duzey={duzey}\r\nag_log=10.0.2.2:{port}\n'.encode())
        ag=('-netdev','user,id=nic','-device','e1000e,netdev=nic')
        a,b=gpt(w/f'{duzey}-usb.img',[(efi,2048,ESP),(usb[1].disk,usb[1].start,DATA)])
        with boot(w,a,nvme,sata,i8042=False,ag_aygitlari=ag) as (q,p,ser):
            c=acilis_konsolu(w,q,p,ser)
            beklenen=b'GIRDI USB; PS2 FADT YOK (8042 yok)'
            assert beklenen in ser.read_bytes(),ser.read_bytes()[-2000:]
            wait_for(p,lambda:int.from_bytes(c.mem(c.sayi('ag_l5'),4),'little')==3,seconds=18)
            assert b'[UYARI] '+beklenen in komut(c,'gunluk uyari')
            assert beklenen not in komut(c,'gunluk hata')
            alici.settimeout(.7)
            satirlar=[]
            while True:
                try:
                    m,es=alici.recvfrom(1024)
                except TimeoutError:
                    break
                assert es[0]=='127.0.0.1'
                satirlar.append(m)
            assert any(b'ACILIS_TSC devir' in m for m in satirlar)==(duzey=='bilgi'),satirlar
            assert any(beklenen in m for m in satirlar)==(duzey!='hata'),satirlar
            c.expected=c.output()
            c.shutdown()
    print('GUNLUK DUZEY',duzey,len(satirlar),flush=True)
