"""Aynı rastgele işlemler, aynı kullanıcı ELF'i ve iki ARM çekirdeği."""
from pathlib import Path
from random import Random
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

import model


def kos(kok, imaj, adet, taban=None):
    # Dalga 209 konuğu en fazla 20 bin adım kabul eder. Her dilim yeni bir disk.
    for i in range(0, adet, 20000):
        w = kok/str(i)
        with patch.object(model, 'Random', lambda _: Random(229+i)):
            model.kos(w, min(adet-i, 20000), imaj)
        if taban:
            subprocess.run(['cmp', taban/str(i)/'d.img', w/'d.img'], check=True)
            print('İMAJ229 eşit', i, min(i+20000, adet), flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler kapalı')
    if len(sys.argv) < 3:
        raise SystemExit('esle229.py eski.img yeni.img [başka.img ...]')
    with TemporaryDirectory(dir='build', prefix='e229-') as td:
        w = Path(td).resolve()
        for i, imaj in enumerate(sys.argv[1:]):
            (w/str(i)).mkdir()
            kos(w/str(i), Path(imaj), 100000, w/'0' if i else None)
