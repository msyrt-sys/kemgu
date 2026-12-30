"""Dalga 174'ün yalnız fd denemesini tabandaki kaynaklardan kur."""
from pathlib import Path
import subprocess as sp
import sys

sys.path.insert(0, 'tests/drivers/hiz174')
import kapi


def oku(p):
    yol = Path(p).resolve().relative_to(Path.cwd())
    return sp.check_output(['git', 'show', f'10cf87887:{yol}'], encoding='utf-8')


kapi.oku = oku
kapi.fd()
