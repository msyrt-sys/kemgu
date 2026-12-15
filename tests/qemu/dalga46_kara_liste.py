"""EFI ayarından seçmeli sürücü kapatma kâhini."""
from pathlib import Path
import sys
from dalga12_imaj import ESP,DATA,gpt
from dalga12_kahin import boot
from dalga41_kur_qemu import acilis_konsolu,komut
from surec_imaj import imajlar
from uefi_imaj import hazirla_uefi

w=Path(sys.argv[1]).resolve()
for ad,ayar in (('tam',b'surucu_kapali=yok\n'),('hda',b'surucu_kapali=hda\n'),
                ('ag',b'surucu_kapali=e1000e\r\nsurucu_kapali=nvme\n')):
    a=w/ad
    a.mkdir(exist_ok=True)
    (a/'k.elf').unlink(missing_ok=True); (a/'k.elf').symlink_to(w/'k.elf')
    (a/'esp').unlink(missing_ok=True); (a/'esp').symlink_to(w/'esp',target_is_directory=True)
    usb,nvme,sata=imajlar(a,{})
    imaj=a/'ayar.img'
    hazirla_uefi(imaj,w/'esp/EFI/BOOT/BOOTX64.EFI',w/'k.elf',tani_ayar=ayar)
    usb=gpt(a/'kara.img',[(imaj,2048,ESP),(usb[1].disk,usb[1].start,DATA)])
    ag=('-netdev','user,id=nic','-device','e1000e,netdev=nic','-audiodev','none,id=ses',
        '-device','intel-hda','-device','hda-output,audiodev=ses')
    with boot(a,usb[0],nvme,sata,ag_aygitlari=ag) as (q,p,ser):
        c=acilis_konsolu(a,q,p,ser)
        def oku(ad):
            return int.from_bytes(c.mem(c.symbols[ad],4),'little')
        assert oku('ag_model')==(0 if ad=='ag' else 2)
        assert (oku('ses_hda_pci')!=0)==(ad!='hda')
        assert (b'NVME YOL' in ser.read_bytes())==(ad!='ag')
        c.shutdown()
    print('KARA LISTE',ad,flush=True)
