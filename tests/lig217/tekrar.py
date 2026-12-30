"""Boyla yön değiştiren farklar. Her boyda farklı kol sırasıyla 61 tekrar."""
from pathlib import Path
import tempfile
from deney import uret
from lig import hazirla
from olc import tablo

ISLER = ['bagac', 'satranc', 'canta', 'lru', 'sobel', 'topo', 'lz4', 'oncelik', 'kume', 'arama']
KOLLAR = ['R', 'W', 'S', 'Y', 'STY', 'STYB', 'Z']


if __name__ == '__main__':
    d = Path(tempfile.mkdtemp(dir='build', prefix='tekrar217-'))
    hazirla(d, isler=ISLER)
    kollar = uret(d, KOLLAR)
    kollar.update(dict.fromkeys(['C', 'CPP', 'N']))
    tablo(d, kollar, ISLER, tur=61)
