"""Sadece ölçümün geçici derleme dizininde eski sürücüleri kur."""
from pathlib import Path
import shutil
import subprocess as sp

TABAN = '10cf8788746eea2899bafe0aa0d8c5759d3bc7ff'
KAYNAK = ('nvme/komut', 'nvme/cekirdek', 'ahci/komut', 'ahci/cekirdek', 'usb/depo', 'usb/xhci_trb')


def suruculer(w, eski):
    shutil.copytree('drivers', w/'drivers')
    if eski:
        for yol in KAYNAK:
            p = Path('drivers')/(yol+'.kem')
            (w/p).write_bytes(sp.check_output(['git', 'show', f'{TABAN}:{p}']))
