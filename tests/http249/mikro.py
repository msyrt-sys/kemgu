"""Yalnız HTTP işlemlerinin TCG pencereleri, disk ve ağ hariç."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, 'tests/ag227')
from olc227 import kos, OKU

if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler kapalı')
    with TemporaryDirectory(dir='build', prefix='m249-') as td:
        kod = OKU(Path(__file__).with_suffix('.kem.in'))
        kos(Path(td).resolve(), Path(sys.argv[1]), False, kod,
            dict.fromkeys('ilk alan yaz yol tarih bag url mime'.split(), 32))
