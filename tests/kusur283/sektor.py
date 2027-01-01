"""Çok sektörlü kümelerde gerçek yazma planını ve sınır bozmalarını dene."""
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, 'tests/dizin212')
from model import derle


def dene(w):
    for ad in ('fs', 'ortak'):
        shutil.copytree(Path('drivers')/ad, w/'drivers'/ad)
    shutil.copy(Path(__file__).with_name('sektor.kem.in'), w/'sektor.kem')
    for kod, ad, eski, yeni in (
        (0, 'sektor', '', ''),
        (11, 'sektor', 'FAT_DIZIN_SEKTOR/b.kume_sektor', 'FAT_DIZIN_SEKTOR'),
        (17, 'sektor_yaz', '>FAT_DIZIN_SEKTOR', '>512'),
        (16, 'sektor_yaz', '>FAT_DIZIN_SEKTOR', '>=FAT_DIZIN_SEKTOR'),
    ):
        p = w/'drivers/fs'/('fat32_'+ad+'.kem')
        s = p.read_text(encoding='utf-8')
        if eski:
            assert s.count(eski) == 1
            p.write_text(s.replace(eski, yeni), encoding='utf-8', newline='')
        program = derle(w, 'sektor.kem', 'dene'+str(kod))
        r = subprocess.run([program], capture_output=True, timeout=10)
        assert r.returncode == kod, (kod, r)
        print('SEKTOR283', 'RED' if kod else 'OK', kod)
        p.write_text(s, encoding='utf-8', newline='')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    with TemporaryDirectory(dir='build', prefix='sektor283-') as td:
        dene(Path(td).resolve())
