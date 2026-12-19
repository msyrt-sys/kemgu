"""Pi donanım kapısı. Geçici dosyalar her koşum için ayrı dizindedir."""
from arm_dtb import dugumler
from rpi_dtb import agac


def sinama():
    for kart in (3, 4):
        d = dugumler(agac(kart))
        assert d['/chosen']['stdout-path'].split(b':')[0].decode() in d
        assert len([y for y in d if y.startswith('/cpus/cpu@')]) == 4
    print('Pi 3/4 FDT fikstürleri OK')


if __name__ == '__main__':
    sinama()
