"""Gerçek girdilerle uzun eşli deneyler. Kısa kapıdan ayrı çalıştırılır."""
import argparse
from hashlib import sha256
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import monotonic
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'qemu'))


def arm(w):
    from dalga53_arm_llvm import elf_derle, GIRIS
    # Her ölçümün IR ve C üretim dizini boş başlar.
    ozetler = set()
    for i, paylas in enumerate('01101'):
        alt = w / str(i)
        alt.mkdir()
        with patch.dict(os.environ, KEMGU_ARM_DENEY_DEPO=str(alt / 'gecici'),
                        KEMGU_ARM_NESNE_PAYLAS=paylas, KEMGU_CEKIRDEK_ONBELLEK='1',
                        KEMGU_CEKIRDEK_ONBELLEK_KOK=str(w / 'depo')), \
                patch.object(subprocess, 'run', wraps=subprocess.run) as kos:
            bas = monotonic()
            elf = elf_derle(alt, 'build/codegen', GIRIS)
            sn = monotonic() - bas
        ozet = sha256(elf.read_bytes()).hexdigest()
        ozetler.add(ozet)
        print('ARM', i, paylas, kos.call_count, f'{sn:.4f}', ozet, flush=True)
    if len(ozetler) != 1:
        raise ValueError('ELF baytları farklı')


def esp(w, dizin):
    from uefi_imaj import hazirla_uefi
    ozetler = set()
    for paylas in '1010101':
        with patch.dict(os.environ, KEMGU_IMAJ_ONBELLEK=paylas, KEMGU_CEKIRDEK_ONBELLEK='1',
                        KEMGU_CEKIRDEK_ONBELLEK_KOK=str(w / 'depo')):
            bas = monotonic()
            hazirla_uefi(w / 'deney.img', dizin / 'esp/EFI/BOOT/BOOTX64.EFI', dizin / 'k.elf')
            sn = monotonic() - bas
        ozet = sha256((w / 'deney.img').read_bytes()).hexdigest()
        ozetler.add(ozet)
        print('ESP', paylas, f'{sn:.5f}', ozet, flush=True)
    if len(ozetler) != 1:
        raise ValueError('İmaj baytları farklı')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--esp', type=Path, help='EFI ve k.elf içeren çalışma dizini')
    a = p.parse_args()
    with TemporaryDirectory(dir='build') as td:
        if a.esp:
            esp(Path(td), a.esp)
        else:
            arm(Path(td))
