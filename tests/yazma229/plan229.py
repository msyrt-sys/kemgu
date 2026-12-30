"""İki sürümün planlarını (sıra dahil) ve tüm disklerini bayt bayt karşılaştır."""
from hashlib import sha256
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

from ortak import derle

D = Path(__file__).parent


def hazirla(w, taban=None):
    for ad in ['fs', 'ortak', 'disk']:
        shutil.copytree(Path('drivers')/ad, w/'drivers'/ad)
    if taban:
        for dosya in ('fs/fat32_sektor_yaz.kem', 'fs/fat32_sektor.kem', 'ortak/bayt.kem'):
            yol = Path('drivers')/dosya
            (w/yol).write_bytes(subprocess.check_output(['git', 'show', f'{taban}:{yol}']))
    shutil.copy(D/'imaj.kem.in', w/'imaj.kem')
    return derle(w, 'imaj.kem', 'imaj')


def kos(p, i):
    yollar = [p.parent/'iz', p.parent/'disk.img']
    for yol in yollar:
        yol.unlink(missing_ok=True)
    assert subprocess.check_output([p, str(i), *yollar], timeout=45).strip() == b'10000'
    assert yollar[1].stat().st_size == 70000*512
    return yollar


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler kapalı')
    with TemporaryDirectory(dir='build', prefix='p229-') as td:
        w = Path(td).resolve()
        eski = hazirla(w/'eski', sys.argv[1])
        yeni = hazirla(w/'yeni')
        for i in range(10):
            for a, b in zip(kos(eski, i), kos(yeni, i), strict=True):
                subprocess.run(['cmp', a, b], check=True)
                print('PLAN229', i, a.name, a.stat().st_size, sha256(a.read_bytes()).hexdigest(), flush=True)
        print('PLAN229 OK 100000')
