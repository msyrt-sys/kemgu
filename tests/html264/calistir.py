"""Dalga 264. Tek zaman sınırı içinde üretim modülleri ve kurulu masaüstü."""
from pathlib import Path
from tempfile import TemporaryDirectory

from hiz import olc
from kapi import duzen
from kes import kes
from masa264 import KAYNAK, kos, oku

if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    with TemporaryDirectory(dir='build', prefix='html264-') as td:
        w = Path(td).resolve()
        duzen(w)
        olc(w)
        kes(w)
        assert not kos(w, oku(KAYNAK))
        print('HTML264 OK')
