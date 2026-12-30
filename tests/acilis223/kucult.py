"""Yeni bir build/ dizinine küçük ELF'ler yaz ve ikisini de masaüstüne aç."""
from pathlib import Path
from shutil import copyfile
import sys
from boyut import kucuk_arm, kucuk_masa, kucuk_pc, rapor
from olc import CEKIRDEK, cekirdek_derle, eklenti, olc


def kucult(w, arm):
    w.mkdir()
    if arm:
        kucuk_arm(w)
        cekirdek = w/'kem_os.elf'
    else:
        cekirdek_derle(w, 'build/codegen', CEKIRDEK)
        kucuk_pc(w)
        cekirdek = w/'k.elf'
        copyfile(cekirdek, w/'esp/KEMGU/CEKIRDEK.ELF')
    masa = w/'masaustu.elf'
    kucuk_masa(masa, arm)
    for yol in (cekirdek, masa):
        rapor(yol)
    eklenti(w)
    olc(w, arm, cekirdek, masa, ayrinti=True)


if __name__ == '__main__':
    hedef = Path(sys.argv[1]).resolve()
    if Path('build').resolve() not in hedef.parents or not __debug__:
        raise ValueError('Yeni build/ alt dizini ve açık denetimler gerekli')
    hedef.mkdir()
    for ad in ('arm', 'pc'):
        kucult(hedef/ad, ad=='arm')
