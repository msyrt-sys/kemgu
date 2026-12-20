"""İmzalı PXE açılışı ile normal ARM FAT kökü arasında iki yönlü deney ağı."""
from pathlib import Path
import sys

from iki import iki
from qemu66 import calisma_dizini, derle
from dalga73_pxe import derle as x86_derle

if __name__ == '__main__':
    with calisma_dizini(prefix='iki73-') as tmp:
        w = Path(tmp)
        c = Path(sys.argv[1])
        x86_derle(w, c.name)
        imaj = derle(w/'arm', c, Path('build/kem_os_comb.kem'))
        iki(w, imaj, c.name)
