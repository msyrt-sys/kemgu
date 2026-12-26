"""Dalga 102 senaryolarını FAT'tan yüklenen masaustu.elf ile çalıştır."""
import argparse
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory

import betik105
import masa104
import oturum104


def kos(w, imaj, ad, gorsel=None, sure=0):
    if ad not in ('dosya', 'ayar', 'terminal', 'pencere'):
        raise ValueError(ad)
    d = 'build/codegen'
    if ad == 'ayar':
        masa104.arm(w, d, imaj)
    else:
        oturum104.kos(w, d, ad, imaj, sure=sure)
        if ad == 'terminal':
            # Geçmiş ve pano sınamasından sonra aynı ELF ile üç betik.
            alt = w/'betikler'
            alt.mkdir()
            betik105.arm(alt, betik105.dosyalar(w/'masaustu.elf'))
    if gorsel:
        gorsel.mkdir(exist_ok=True, parents=True)
        for yol in w.glob('*.png'):
            shutil.copyfile(yol, gorsel/('codex102_'+yol.name))


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('isler', nargs='*', default=['dosya', 'terminal', 'ayar', 'pencere'])
    p.add_argument('--gorsel', type=Path)
    p.add_argument('--sure', type=int, default=0, help='pencere oturumunun en az süresi (sn)')
    a = p.parse_args()
    if a.sure < 0 or (a.sure and a.isler != ['pencere']):
        p.error('--sure yalnız pencere oturumunda kullanılır')
    for ad in a.isler:
        with TemporaryDirectory(dir='build', prefix='m102-') as tmp:
            kos(Path(tmp).resolve(), Path('build/kem_os.img').resolve(), ad, a.gorsel, a.sure)
