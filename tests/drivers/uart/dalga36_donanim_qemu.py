"""OVMF donanım raporunu QMP PCI verisi ve USB FAT32 içeriğiyle karşılaştır."""

import argparse
from pathlib import Path
import re

from dalga36_pty_qemu import qemu_pty, uefi_komutu
from dalga12_fat import Fat
from seri_kosucu import HAZIR, SeriKosucu
from surec_imaj import usb_hazirla
from uefi_imaj import hazirla_uefi


def qmp_aygitlari(kopru):
    for aygit in kopru:
        yield aygit
        if 'pci_bridge' in aygit:
            yield from qmp_aygitlari(aygit['pci_bridge'].get('devices', []))


def deney(kok, usb):
    komut = uefi_komutu(kok)
    if usb:
        esp, veri = usb_hazirla(kok, {})
        disk = esp.disk
        bagla = 'usb-storage,bus=x.0,drive=d,bootindex=1'
    else:
        disk = kok / 'disk.img'
        hazirla_uefi(disk, kok / 'esp/EFI/BOOT/BOOTX64.EFI', kok / 'k.elf')
        bagla = 'ide-hd,drive=d,bus=ide.0,bootindex=1'
    nvme = kok / 'nvme.img'
    with nvme.open('wb') as dosya:
        dosya.truncate(4 * 1024 * 1024)
    komut[komut.index('-vga')+1] = 'std'
    komut += ['-smbios', 'type=0,version=KEMGU-OVMF', '-smbios', 'type=1,manufacturer=KEMGU,product=QEMU-DENEME',
              '-device', 'qemu-xhci,id=x', '-device', 'usb-kbd,bus=x.0', '-device', 'usb-mouse,bus=x.0',
              '-drive', f'file={disk},if=none,id=d,format=raw', '-device', bagla,
              '-drive', f'file={nvme},if=none,id=n,format=raw', '-device', 'nvme,drive=n,serial=kemgu,id=nvme',
              '-device', 'ich9-intel-hda,id=hda', '-netdev', 'user,id=lan,restrict=on',
              '-device', 'e1000e,netdev=lan,id=intel', '-netdev', 'user,id=lan2,restrict=on',
              '-device', 'rtl8139,netdev=lan2,id=rtl']
    with qemu_pty(kok, komut) as (_, qmp, hedef), (kok / 'rapor.jsonl').open('w', encoding='utf-8') as gunluk:
        with SeriKosucu(hedef, gunluk) as seri:
            qmp.call('cont')
            seri.bekle()
            girdi = seri.komut('donanim rapor usb')
            rapor = girdi[girdi.index(b'\nCPU ')+1:-len(HAZIR)]
            assert b'\nBELLEK bolge sayfa ' in rapor
            assert re.search(rb'\nACPI_TABLO FACP \d+ \d+ OEM \S+', rapor)
            assert 'CPUID aile model çekirdek '.encode() in rapor
            assert re.search(rb'\nRASTGELE CPUID rdrand rdseed [01] [01]\n', rapor)
            assert b'GOP_KIP 640 480 ' in rapor
            assert b'\nUSB_ARAYUZ ' in rapor and b'\nUSB_UC ' in rapor
            assert b'SMBIOS BIOS KEMGU-OVMF\n' in rapor
            assert b'SMBIOS model QEMU-DENEME\n' in rapor
            assert 'SMBIOS üretici KEMGU\n'.encode() in rapor
            bulunan = set()
            for aygit in qmp_aygitlari([a for b in qmp.call('query-pci') for a in b['devices']]):
                kimlik = aygit['qdev_id']
                if kimlik not in ('intel', 'rtl', 'hda', 'nvme'):
                    continue
                bulunan.add(kimlik)
                b, d, f = aygit['bus'], aygit['slot'], aygit['function']
                v, u = aygit['id']['vendor'], aygit['id']['device']
                onek = f'PCI_AYGIT 0000:{b:02x}:{d:02x}.{f} {v:04x}:{u:04x} '.encode()
                ad = {'intel': 'Ethernet e1000e', 'rtl': 'Ethernet Realtek sürücü yok',
                      'hda': 'HDA sürücü yok', 'nvme': 'NVMe nvme'}[kimlik]
                satir, = [s for s in rapor.splitlines() if s.startswith(onek)]
                assert satir.endswith(ad.encode()), satir
                for r in aygit['regions']:
                    if r['address'] > 0 and r['size'] > 0:
                        bdf = 256*b + 8*d + f
                        bar = f'PCI_BAR {bdf} {r["bar"]} 0x{r["address"]:016x} {r["size"]} '.encode()
                        assert bar in rapor, (kimlik, bar)
            assert bulunan == {'intel', 'rtl', 'hda', 'nvme'}
            if usb:
                assert b'\nHATA ' not in rapor, rapor[-300:]
            else:
                assert b'\nHATA USB veri bolumu yok\n' in rapor
    if usb:
        fat = Fat(veri.read())
        assert fat.get('/donanim.txt') == rapor
        fat.verify_info()
    sabitler = (b'PCI_AYGIT ', b'USB_ARAYUZ ', b'USB_UC ', b'SMBIOS ', b'GOP_KIP ', b'CPUID ')
    (kok / 'rapor-sabit.txt').write_bytes(b'\n'.join(s for s in rapor.splitlines() if s.startswith(sabitler)))
    print(f'DONANIM RAPOR {"USB dosyası" if usb else "USB yok"}: {len(rapor.splitlines())} satır', flush=True)


if __name__ == '__main__':
    secenek = argparse.ArgumentParser(description=__doc__)
    secenek.add_argument('kok', type=Path)
    secenek.add_argument('--usb-yok', action='store_true')
    a = secenek.parse_args()
    deney(a.kok.resolve(), not a.usb_yok)
