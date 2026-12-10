"""Bir PTY oturumunda konuğun ürettiği RESET ve S5 SHUTDOWN olaylarını ölç."""

import argparse
from pathlib import Path

from dalga36_pty_qemu import bekle, qemu_pty, uefi_komutu
from seri_kosucu import HAZIR, SeriKosucu
from uefi_imaj import hazirla_uefi


def deney(kok, reset_yolu):
    disk = kok / 'disk.img'
    hazirla_uefi(disk, kok / 'esp/EFI/BOOT/BOOTX64.EFI', kok / 'k.elf')
    komut = uefi_komutu(kok) + ['-no-shutdown', '-nic', 'none', '-device', 'qemu-xhci,id=x',
                               '-drive', f'file={disk},if=none,id=d0,format=raw',
                               '-device', 'ide-hd,drive=d0,bus=ide.0,bootindex=1']
    with qemu_pty(kok, komut) as (qemu, qmp, hedef), (kok / 'guc.jsonl').open('w', encoding='utf-8') as gunluk:
        with SeriKosucu(hedef, gunluk) as seri:
            qmp.call('cont')
            ilk = seri.bekle()
            assert b'ACPI_S5 ' in ilk and b'ACPI_DSDT ' in ilk, ilk[-600:]
            qmp.call('query-status')
            ilk_olay = len(qmp.olaylar)
            ikinci = seri.komut('yeniden')
            assert f'GUC YENIDENBASLAT {reset_yolu}\n'.encode() in ikinci
            assert ikinci.count(b'KEMGU-OS UEFI\n') == 1 and ikinci.endswith(HAZIR)
            assert b'ACPI_S5 ' in ikinci and b'\nguc-acildi\n' in seri.komut('echo guc-acildi')
            seri.gonder(b'kapat\r')
            seri.bekle('Sistem kapatılıyor.\n'.encode(), sure=5)
            bekle('S5 QMP durumu', lambda: qmp.call('query-status')['status'],
                  lambda d: d == 'shutdown', sure=10, surec=qemu)
            guc = [(o['event'], o['data']['reason']) for o in qmp.olaylar[ilk_olay:]
                   if o['event'] in ('RESET', 'SHUTDOWN') and o.get('data', {}).get('guest')]
            assert guc == [('RESET', 'guest-reset'), ('SHUTDOWN', 'guest-shutdown')], guc
    print(f'GÜÇ PTY {reset_yolu}: RESET, ikinci kabuk ve S5 SHUTDOWN', flush=True)


if __name__ == '__main__':
    secenek = argparse.ArgumentParser(description=__doc__)
    secenek.add_argument('kok', type=Path)
    secenek.add_argument('--reset-yolu', choices=('FADT', 'CF9'), default='FADT')
    a = secenek.parse_args()
    deney(a.kok.resolve(), a.reset_yolu)
