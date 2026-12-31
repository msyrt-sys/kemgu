"""Üretim döngülerini tek vCPU'da tek/çift uçlar ve bekçilerle dene."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from olc import islev, kaynak, konuk, kur


def dene(x):
    arm = Path('runtime/mimari/arm64/kem_vfs_hw.kem')
    pc = Path('runtime/mimari/x86_64')
    ek = ([(pc/'kem_pci_hw.kem', 'kem_mmio_yaz32'),
           (Path('drivers/acilis/uefi.kem'), 'gop_renk'),
           (pc/'kem_ekran_bga.kem', 'lfb_satir_kopyala')] if x else
          [(arm, 'arf_masa_piksel'), (arm, 'arf_masa_doldur')])
    kod = ''.join(islev(p, ad, None) for p, ad in ek)
    # Bir sözcük atlanınca yalnız piksel kâhini hata vermeli.
    hedef = 'movq %rax,8(%rdi)' if x else 'kg_yaz64(yer+8,cift);'
    assert kod.count(hedef) == 1
    for boz in (False, True):
        with TemporaryDirectory(dir='build', prefix='p279-') as td:
            w = Path(td)
            s = kaynak(x) + (kod.replace(hedef, '') if boz else kod)
            kur(w, x, s, '-include', Path(__file__).with_suffix('.h'))
            konuk(w, x, b'piksel' if boz else b'PIKSEL279 260')
    print('PIKSEL279 OK', 'x86_64' if x else 'ARM64', '260 durum ve eksik yazma')


if __name__ == '__main__':
    if not __debug__ or sys.argv[1:] not in (['arm'], ['pc']):
        raise ValueError('arm veya pc gerekli')
    dene(sys.argv[1] == 'pc')
