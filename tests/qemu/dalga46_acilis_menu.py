"""UEFI menüsü için bağımsız piksel ve açılış kâhini."""
from tus import gonder as tus_gonder
from pathlib import Path
import sys
import time
from dalga12_fat import Fat
from dalga12_imaj import ESP, DATA, gpt
from dalga12_kahin import Console, boot, screendump, wait_for
from psf_kahin import font_yukle, glif_ciz, karsilastir
from surec_imaj import imajlar
from uefi_imaj import hazirla_uefi

w=Path(sys.argv[1]).resolve()
for tus,kip in (('2','GUVENLI'),('3','AYRINTILI'),('9','NORMAL'),('4','NORMAL')):
    a=w/tus
    a.mkdir(exist_ok=True)
    (a/'k.elf').symlink_to(w/'k.elf')
    (a/'esp').symlink_to(w/'esp',target_is_directory=True)
    usb,nvme,sata=imajlar(a,{})
    ilk=a/'ayar.img'
    hazirla_uefi(ilk,w/'esp/EFI/BOOT/BOOTX64.EFI',w/'k.elf',tani=tus=='4',tani_ayar=b'acilis_menu=1\n')
    usb=gpt(a/'menu-usb.img',[(ilk,2048,ESP),(usb[1].disk,usb[1].start,DATA)])
    ag=('-netdev','user,id=nic,restrict=on','-device','e1000e,netdev=nic','-audiodev','none,id=ses',
        '-device','intel-hda','-device','hda-duplex,audiodev=ses')
    with boot(a,usb[0],nvme,sata,ag_aygitlari=ag,smp=2) as (q,p,ser):
        wait_for(p,lambda:ser.exists() and b'KEMGU ACILIS MENUSU' in ser.read_bytes(),seconds=35)
        t=time.monotonic()
        gen,yuk,px=screendump(q.f,a/'menu.ppm',q.response)
        tus_gonder(q.call, [tus])
        font=font_yukle()
        beklenen=[0x17283b]*(gen*yuk)
        for y in range(64,88):
            beklenen[y*gen+28:y*gen+274]=[0x29445d]*246
        for y,m,arka in ((26,'KEMGU ACILIS MENUSU',0x17283b),(68,'1 NORMAL',0x29445d),
                         (96,'2 GUVENLI KIP',0x17283b),(124,'3 AYRINTILI GUNLUK',0x17283b),(152,'4 BELLEK TESTI',0x17283b),
                         (180,'5 SERI KONSOL OTOMATIK',0x17283b)):
            for x,c in enumerate(m):
                glif_ciz(beklenen,gen,yuk,font,36+x*8,y,ord(c),0xe6eef5,arka)
        fark,ilk=karsilastir(px,beklenen,gen)
        assert fark==0,(fark,ilk)
        wait_for(p,lambda:b'KEMGU EFI KIP' in ser.read_bytes(),seconds=5)
        if tus=='9':
            assert time.monotonic()-t>=2.3
        c=Console(a,q,p,ser)
        s=ser.read_bytes()
        assert f'KEMGU EFI KIP {kip}'.encode() in s,s
        assert (b'TANI ACILIS' in s)==(kip=='AYRINTILI')
        assert (b'NVME YOL' in s)==(kip!='GUVENLI')
        assert (b'SMP_AP ' in s)==(kip!='GUVENLI')
        assert int.from_bytes(c.mem(c.symbols['ag_model'],4),'little')==(0 if kip=='GUVENLI' else 2)
        assert (int.from_bytes(c.mem(c.symbols['ses_hda_pci'],4),'little')!=0)==(kip!='GUVENLI')
        c.shutdown()
    assert (b'KEMGU EFI BELLEK TESTI TAMAM' in s)==(tus=='4')
    if tus=='4':
        gunluk=Fat(usb[0].read()).get('/EFI/KEMGU/GUNLUK.TXT')
        assert b'EFI BELLEK TESTI TAMAM' in gunluk
    print(f'MENU {kip} {gen}x{yuk}',flush=True)
