"""Yalnız çalışma anında doğru işlevin çıktı farkını kabul et."""
from pathlib import Path
import subprocess as sp
import tempfile

from eslik import kur, lig

BOZ = [
    ('json','dizgi206','vektor_sakla(b, i + 49, f);','vektor_sakla(b, i + 49, a);'),
    ('json','agac206','(0 - v % 10) olarak tam32','0'),
    ('json','dizgi206','vektor_esit(v & maske, sıfır)','vektor_esit(v, sıfır)'),
]


def dene(d):
    for grup,ad,a,b in BOZ:
        exe = kur(d,grup,(a,b))
        p = sp.run([exe,'256'],cwd=d,capture_output=True,encoding='utf-8',timeout=15)
        if p.returncode != 3 or not p.stderr.startswith('FARK '+ad+' tur='):
            raise ValueError((a,p.returncode,p.stdout,p.stderr))
        print('KIRMIZI',a,p.stderr.strip(),flush=True)


if __name__ == '__main__':
    lig.sinirla()
    with tempfile.TemporaryDirectory(dir='build',prefix='boz206-') as td:
        dene(Path(td))
