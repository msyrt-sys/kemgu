"""Aynı ARM deney grubundaki değişmez ara ürünleri bir kez üret."""
from hashlib import sha256
import os
from pathlib import Path
import shutil
import subprocess

from urun208 import anahtar, ortak


def depo():
    if os.getenv('KEMGU_CEKIRDEK_ONBELLEK') != '0':
        return os.getenv('KEMGU_ARM_DENEY_DEPO')


def ir_uret(derleyici, suzgec, kaynak, ham, ir):
    secenek = ('--llvm', '--mimari', 'arm64')
    betik = 'test/strip_defined_declares.awk'

    def yaz(dizin):
        with (dizin / ham.name).open('wb') as f:
            subprocess.run([derleyici, *secenek, kaynak], stdout=f, check=True)
        with (dizin / ir.name).open('wb') as f:
            subprocess.run([suzgec, '-f', betik, dizin / ham.name], stdout=f, check=True)

    kok = depo()
    if not kok:
        return yaz(ir.parent)
    ad = anahtar('arm-ir', (derleyici, suzgec), (__file__, kaynak, betik),
                 (*secenek, ham.name, ir.name))
    yol = ortak(Path(kok), ad, (ham.name, ir.name), yaz)
    for hedef in (ham, ir):
        shutil.copyfile(yol / hedef.name, hedef)


def c_nesnesi(clang, bayraklar, kaynak, hedef):
    def yaz(dizin):
        subprocess.run([clang, *bayraklar, '-c', kaynak, '-o', dizin / hedef.name], check=True)

    kok = depo()
    if not kok:
        return yaz(hedef.parent)
    # Sistem başlıkları ve tanımlı makrolar da girdidir. Harici assembler
    # girdilerinin içeriği ön işlemciye görünmezse paylaşma.
    metin = subprocess.check_output([clang, *bayraklar, '-E', '-dD', kaynak])
    if b'.incbin' in metin.lower() or b'.include' in metin.lower():
        return yaz(hedef.parent)
    ad = anahtar('arm-c', (clang,), (__file__, kaynak),
                 (*bayraklar, hedef.name, sha256(metin).hexdigest()))
    yol = ortak(Path(kok), ad, (hedef.name,), yaz)
    shutil.copyfile(yol / hedef.name, hedef)
