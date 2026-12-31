"""Yalnız deney. Adayın denetimleri ve girdi kümesi bütün kollarda aynı."""
from pathlib import Path
import sys
import tempfile
from dokum import govde, tur, yukler
from olc import derle, dinamik, uret

DAL = ['-mllvm', '-phi-node-folding-threshold=0',
       '-mllvm', '-two-entry-phi-node-folding-threshold=0',
       '-mllvm', '-disable-early-ifcvt']
SEC = ['-mllvm', '-phi-node-folding-threshold=16',
       '-mllvm', '-two-entry-phi-node-folding-threshold=24']


def dene(d, arac, no):
    irler = uret(d, arac)
    taban = dinamik(d, irler)
    geri = sorted(taban, key=lambda ad: taban[ad][1]/taban[ad][2], reverse=True)[:3]
    kollar = {
        1: [('dal', DAL), ('seç', SEC)],
        2: [(f'aç{n}', ['-mllvm', f'-unroll-count={n}']) for n in (2, 4)],
        3: [('tek', ['-fno-unroll-loops']), ('dal2', DAL+['-mllvm', '-unroll-count=2'])],
    }
    print('iş', 'kol', 'C', 'aday', 'deney', 'düşüş_yüzde', 'ARM_seç', 'x86_seç',
          'x86_yük', 'x86_komut', sep='\t')
    for kol, ayar in [('aday', [])]+kollar[no]:
        son = dinamik(d, irler, ayar)
        asm = [[derle(hedef, ir, ek=ayar) for ir in irler]
               for hedef in ('aarch64', 'x86_64')]
        for ad in (taban if no == 1 else geri):
            sonuc, k, c = taban[ad]
            if sonuc != son[ad][0] or c != son[ad][2]:
                raise ValueError((ad, kol, son[ad]))
            say = son[ad][1]
            secim = []
            for i, (a, b) in enumerate(asm):
                g = govde(b, 'main') if ad == 'tarama' else govde(a, ad+'287')
                iz = tur(g, bool(i))
                secim.append(sum(s.startswith(('csel', 'csinc', 'cset', 'cmov', 'set')) for s in iz))
            print(ad, kol, c, k, say, f'{100*(1-say/k):.2f}', *secim, yukler(iz, True),
                  len(iz), sep='\t', flush=True)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory(dir='build', prefix='tur287-') as td:
        dene(Path(td), sys.argv[1], int(sys.argv[2]))
