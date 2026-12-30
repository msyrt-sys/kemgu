"""Son ligdeki en büyük K/C süre oranlarını iki ayrı deneyde yeniden ölç."""
import csv
from pathlib import Path
import sys
import tempfile

from lig_olc import olc
from lig import hazirla, oku, yaz

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'lig265'))
from ek import ac, yerlesim


def dene(ll, tur):
    dosya = Path('docs/drivers/codex276_lig.tsv')
    with dosya.open(encoding='utf-8', newline='') as f:
        veri = [r for r in csv.DictReader(f, delimiter='\t') if r['boy'] == '2']
    if len(veri) != 34:
        raise ValueError('Eksik lig')
    sirali = sorted(veri, key=lambda r: float(r['K/C_ns']), reverse=True)
    isler = [r['iş'] for r in sirali[:3]]
    ir = oku(ll)
    if tur == '2':
        deney = {'U2': ac(ir, 2), 'U4': ac(ir, 4)}
    elif tur == '3':
        deney = {'H': yerlesim(ir, 'hot'), 'A': yerlesim(ir, 'align 64')}
    else:
        raise ValueError(tur)
    with tempfile.TemporaryDirectory(dir='build', prefix='tur276-') as td:
        d = Path(td)
        hazirla(d, isler=isler)
        kollar = {'K': ll, 'C': None}
        for ad, s in deney.items():
            kollar[ad] = d/(ad+'.ll')
            yaz(kollar[ad], s)
        olc(d, kollar, isler)


if __name__ == '__main__':
    dene(Path(sys.argv[1]), sys.argv[2])
