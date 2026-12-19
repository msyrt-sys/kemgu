from pathlib import Path
import sys
from calisma_dizini import calisma_dizini
from rpi_birim import dene
"""Pi donanım kapısı. Geçici dosyalar her koşum için ayrı dizindedir."""
from arm_dtb import dugumler
from rpi_dtb import agac


def sinama():
    for kart in (3, 4):
        d = dugumler(agac(kart))
        assert d['/chosen']['stdout-path'].split(b':')[0].decode() in d
        assert len([y for y in d if y.startswith('/cpus/cpu@')]) == 4
    for derleyici in ('build/kemgu', 'build/codegen'):
        with calisma_dizini(prefix='pi-') as td:
            dene(Path(td), derleyici)


if __name__ == '__main__':
    sinama()
