#!/usr/bin/env python3
"""UEFI ağ açılışı için koçan ve aynı ELF'ten tek dosyalı PXE/HTTP yükü üret."""

import argparse
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory

KOK = Path(__file__).resolve().parents[2]
CLANG = ['clang', '--target=x86_64-unknown-windows']


def uret(elf, cikti):
    if not 64 <= elf.stat().st_size <= 64 * 1024 * 1024:
        raise ValueError('Çekirdek imajı boyutu geçersiz')
    cikti.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix='.ag-', dir=cikti) as dizin:
        gecici = Path(dizin)
        shutil.copyfile(elf, gecici / 'CEKIRDEK.ELF')
        (gecici / 'yuk.S').write_text('''
.section .rdata,"dr"
.balign 8
.globl kemgu_ag_elf, kemgu_ag_elf_son
kemgu_ag_elf:
.incbin "CEKIRDEK.ELF"
kemgu_ag_elf_son:
''', encoding='ascii')
        subprocess.run([*CLANG, '-c', 'yuk.S', '-o', 'yuk.obj'], cwd=gecici, check=True)
        subprocess.run([*CLANG, '-ffreestanding', '-fno-stack-protector', '-fno-builtin', '-mno-red-zone',
                        '-Wall', '-Wextra', '-Werror', '-O2', '-DKEMGU_AG_ACILIS', '-c',
                        str(KOK / 'boot/efi/stub.c'), '-o', 'stub.obj'], cwd=gecici, check=True)
        subprocess.run(['lld-link', '-subsystem:efi_application', '-entry:efi_main', '-nodefaultlib',
                        '-out:BOOTX64.EFI', 'stub.obj', 'yuk.obj'], cwd=gecici, check=True)
        for dosya in ('CEKIRDEK.ELF', 'BOOTX64.EFI'):
            (gecici / dosya).replace(cikti / dosya)


if __name__ == '__main__':
    secenek = argparse.ArgumentParser(description=__doc__)
    secenek.add_argument('elf', type=Path)
    secenek.add_argument('cikti', type=Path)
    a = secenek.parse_args()
    uret(a.elf, a.cikti)
