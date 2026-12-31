"""Günlükler penceresini ve üç UDP durumunu QMP piksellerinden denetle."""
import gorunum139
from pathlib import Path
import shutil
import socket
import sys

from dalga12_imaj import DATA, ESP, gpt
from dalga12_kahin import boot, wait_for
from dalga33_pencere_kahin import git
from dalga41_kur_qemu import acilis_konsolu
from dalga42_masaustu_kahin import dugme_bekle, uygulama_hucre
from surec_elf import derle
from surec_imaj import imajlar
from uefi_imaj import hazirla_uefi


def kos(w, derleyici):
    masa = w/'masaustu.elf'
    derle(derleyici, Path('test/kullanici/masaustu.kem'), masa)
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as alici:
        alici.bind(('127.0.0.1', 0))
        ayar = f'ag_log=10.0.2.2:{alici.getsockname()[1]}\n'.encode()
        for kip, durum in (('kapali','kapalı'), ('ag-yok','ağ bekliyor'), ('acik','açık')):
            e = w/kip
            e.mkdir()
            for ad in ('k.elf', 'esp'):
                kaynak = w/ad
                if kaynak.is_dir():
                    shutil.copytree(kaynak, e/ad)
                else:
                    shutil.copyfile(kaynak, e/ad)
            usb, nvme, sata = imajlar(e, {})
            efi = e/'gunluk.img'
            hazirla_uefi(efi, e/'esp/EFI/BOOT/BOOTX64.EFI', e/'k.elf',
                         tani=True, tani_ayar=None if kip=='kapali' else ayar, masaustu=masa.read_bytes())
            usb, _ = gpt(e/'konuk.img', [(efi,2048,ESP), (usb[1].disk,usb[1].start,DATA)])
            ag = ('-nic','none')
            if kip=='acik':
                ag = ('-netdev','user,id=n0','-device','e1000e,netdev=n0')
            with boot(e, usb, nvme, sata, gop_coz=(1280,800), ag_aygitlari=ag) as (q, p, ser):
                c = acilis_konsolu(e, q, p, ser)
                uygulama_hucre(c, *gorunum139.hucre(), '> ')
                if kip=='acik':
                    wait_for(p, lambda: int.from_bytes(c.mem(c.sayi('ag_l5'),4),'little')==3, seconds=18)
                for x,y in ((40,787),(40,760)):
                    git(c,x,y)
                    dugme_bekle(c,True)
                    dugme_bekle(c,False)
                uygulama_hucre(c, *gorunum139.yalin(2, baslik=True), 'Günlükler',arka=gorunum139.PNC_ODAK)
                uygulama_hucre(c, *gorunum139.yalin(2), 'KEMGU 1 ')
                uygulama_hucre(c, *gorunum139.yalin(2, satir=19), f'UDP günlük {durum}',arka=gorunum139.ALT,satirlar=3)
                q.call('quit')
                assert p.wait(timeout=5)==0
            print(f'Günlükler {kip}: başlık, ESP kaydı ve UDP durumu eşleşti',flush=True)


if __name__=='__main__':
    kos(Path(sys.argv[1]).resolve(), Path(sys.argv[2]))
