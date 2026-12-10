"""Kılavuzdaki 64 MiB, USB'den SATA'ya kabuk kopyasını profiliyle çalıştır."""
import os
from pathlib import Path
import subprocess
import sys

from surec_elf import derle


if __name__ == '__main__':
    w = Path(sys.argv[1]).resolve()
    derle(os.environ['SUREC_KAHIN_DERLEYICI'],
          Path('tests/drivers/fs/buyuk_disk_konuk.kem'), w/'buyuk.elf')
    subprocess.run([sys.executable, 'tests/drivers/fs/buyuk_disk_kahin.py',
                    w, '--yalniz-usb', '--cp-kapisi'], check=True)
