#!/usr/bin/env python3
"""UEFI ağ açılışı için koçan ve aynı ELF'ten tek dosyalı PXE/HTTP yükü üret."""

import argparse
from pathlib import Path
import shutil
import struct
import subprocess
from tempfile import TemporaryDirectory

KOK = Path(__file__).resolve().parents[2]
CLANG = ['clang', '--target=x86_64-unknown-windows']


def kurulum_yuku(imaj, cikti):
    # Diskteki sıfır sayfaları PXE/HTTP üzerinden taşımaya gerek yoktur.
    boy = imaj.stat().st_size
    if not 34*1024*1024 <= boy <= 128*1024*1024 or boy % 512:
        raise ValueError('Kurulum imajı 34..128 MiB ve sektör hizalı olmalı')
    sifir = bytes(4096)
    with imaj.open('rb') as kaynak, cikti.open('wb') as hedef:
        hedef.write(struct.pack('<Q', boy))
        for ofset in range(0, boy, 4096):
            sayfa = kaynak.read(min(boy-ofset, 4096))
            if len(sayfa) != min(boy-ofset, 4096):
                raise ValueError('Kurulum imajı okuma sırasında değişti')
            if sayfa != sifir[:len(sayfa)]:
                hedef.write(struct.pack('<Q', ofset))
                hedef.write(sayfa)
        if kaynak.read(1):
            raise ValueError('Kurulum imajı okuma sırasında değişti')


def uret(elf, cikti, kurulum_imaji=None):
    if not 64 <= elf.stat().st_size <= 64 * 1024 * 1024:
        raise ValueError('Çekirdek imajı boyutu geçersiz')
    cikti.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix='.ag-', dir=cikti) as dizin:
        gecici = Path(dizin)
        shutil.copyfile(elf, gecici / 'CEKIRDEK.ELF')
        yuk = '''
.section .rdata,"dr"
.balign 8
.globl kemgu_ag_elf, kemgu_ag_elf_son
kemgu_ag_elf:
.incbin "CEKIRDEK.ELF"
kemgu_ag_elf_son:
'''
        secenekler = ['-DKEMGU_AG_ACILIS']
        if kurulum_imaji is not None:
            kurulum_yuku(kurulum_imaji, gecici / 'KURULUM.BIN')
            yuk += '''
.balign 8
.globl kemgu_ag_kur, kemgu_ag_kur_son
kemgu_ag_kur:
.incbin "KURULUM.BIN"
kemgu_ag_kur_son:
'''
            secenekler.append('-DKEMGU_AG_KURULUM')
        (gecici / 'yuk.S').write_text(yuk, encoding='ascii')
        subprocess.run([*CLANG, '-c', 'yuk.S', '-o', 'yuk.obj'], cwd=gecici, check=True)
        subprocess.run([*CLANG, '-ffreestanding', '-fno-stack-protector', '-fno-builtin', '-mno-red-zone',
                        '-Wall', '-Wextra', '-Werror', '-O2', *secenekler, '-c',
                        str(KOK / 'boot/efi/stub.c'), '-o', 'stub.obj'], cwd=gecici, check=True)
        subprocess.run(['lld-link', '-subsystem:efi_application', '-entry:efi_main', '-nodefaultlib',
                        '-out:BOOTX64.EFI', 'stub.obj', 'yuk.obj'], cwd=gecici, check=True)
        for dosya in ('CEKIRDEK.ELF', 'BOOTX64.EFI'):
            (gecici / dosya).replace(cikti / dosya)


if __name__ == '__main__':
    secenek = argparse.ArgumentParser(description=__doc__)
    secenek.add_argument('elf', type=Path)
    secenek.add_argument('cikti', type=Path)
    secenek.add_argument('--kurulum-imaji', type=Path)
    a = secenek.parse_args()
    uret(a.elf, a.cikti, a.kurulum_imaji)
