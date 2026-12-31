"""Aynı arka plan kâhininde sonlu ve sürekli hesabın erken çıkış deneyi."""
import argparse
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

KOK = Path(__file__).resolve().parents[3]
for yol in ('tests/qemu', 'tools', 'tools/codex'):
    sys.path.insert(0, str(KOK/yol))

from dalga43_surec import CEKIRDEK, cekirdek_derle
from surec_elf import CODEGEN, derle
from surec_kahin import kos
from yuk170 import olcum_elfi


def dene(w, eski):
    # Hızlı uçta sonlu iş ilk gözlemden önce bitebilir. Toplama işini
    # yalnız geçici ELF'te sıfırla. Argüman ayrımı ve çekirdek değişmez.
    degisim = [('tekrar=200;', 'tekrar=0;')]
    if eski:
        # Yalnız "surekli" seçimini kapat. Ürün kaynağına yazma.
        degisim.append(('kag_esit(sis_argv(argv,2),"surekli")', 'yanlış'))
    dizin = w/'kullanici'
    dizin.mkdir()
    (dizin/'hesap.elf').write_bytes(olcum_elfi(w, 'hesap', degisim))
    derle(CODEGEN, Path('test/kullanici/merhaba.kem'), dizin/'merhaba.elf')
    cekirdek_derle(w, CODEGEN, CEKIRDEK)
    kos(w, 1, 'arka')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--eski', action='store_true', help='Sonlu yük geri gelsin, canlılık denetimi kırılmalı')
    a = p.parse_args()
    with TemporaryDirectory(dir='build', prefix='boz170-') as d:
        dene(Path(d).resolve(), a.eski)
