"""Üretim ipucunu tek başına boz. Çalışan kodda ve kapıda ayrı ayrı dene."""
from pathlib import Path
import tempfile
from kapi import DAL, IPUCU, asim, kapi
from olc import RT, dinamik, kos, oku, uret, yaz


def boz(d):
    kod = oku(Path('selfhost/codegen.kem'))
    if kod.count(DAL+IPUCU) != 1:
        raise ValueError('Dal tek değil')
    f = yaz(d/'boz.kem', kod.replace(DAL+IPUCU, DAL))
    ll = yaz(d/'boz.ll', kos('build/kurucu', '--llvm', '--tahliye', f))
    exe = d/'boz'
    kos('clang', '-O0', ll, RT, '-lm', '-o', exe)
    irler = uret(d, exe)
    print('Bozuk üretim', dinamik(d, irler))
    fazla = asim(irler)
    if not all(any(r[:2] == (h, 'tarama') for r in fazla) for h in ('aarch64', 'x86_64')):
        raise ValueError('Bozma komut tavanlarından kaçtı')
    try:
        kapi(d, exe)
    except ValueError as e:
        if str(e) != 'Yardımcıların tek farkı dal ağırlığı olmalı':
            raise
        print('KIRMIZI', e, fazla)
    else:
        raise ValueError('Bozma yapı kapısından kaçtı')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory(dir='build', prefix='boz287-') as td:
        boz(Path(td))
