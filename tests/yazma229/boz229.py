"""Bozmalar yalnız geçici kopyada derlenir. Derleme kırmızısı kabul edilmez."""
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory

from ortak import derle

D = Path(__file__).parent


def konum(w):
    for ad in ['fs', 'ortak']:
        shutil.copytree(Path('drivers')/ad, w/'drivers'/ad)
    dosya = w/'konum.kem'
    s = (w/'drivers/fs/fat32_sektor_yaz.kem').read_text(encoding='utf-8')
    s += (D/'konum.kem.in').read_text(encoding='utf-8')
    for eski, yeni, kod in [
        ('', '', 0),
        ('s.yaz_surumu==s.bag_surumu ve ', '', 18),
        ('ve s.yaz_zinciri[0]==ilk', '', 16),
        ('s.yaz_sonraki=k;', 's.yaz_sonraki=0;', 4),
        ('s.yaz_en_buyuk=onceki_en_buyuk;', 's.yaz_en_buyuk=0;', 4),
        ('tut ve s.yaz_surumu==', 'yanlış ve s.yaz_surumu==', 7),
    ]:
        assert not eski or s.count(eski) == 1
        dosya.write_text(s.replace(eski, yeni), encoding='utf-8', newline='')
        p = derle(w, dosya.name, 'dene')
        r = subprocess.run([p], timeout=5).returncode
        assert r == kod, (eski, kod, r)
        print('KONUM229', 'RED' if kod else 'OK', r, eski, flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler kapalı')
    with TemporaryDirectory(dir='build', prefix='b229-') as td:
        konum(Path(td).resolve())
