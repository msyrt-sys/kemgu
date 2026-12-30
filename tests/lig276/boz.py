"""Üç ayrı kaynak bozmasını tohumdan kur. Kısa kapı dışında çalışır."""
from pathlib import Path
import subprocess as sp
import tempfile

from kapi import ORNEK, RT, izler, kapi, kos, sonuc


def boz(d):
    kaynak = Path('selfhost/codegen.kem').read_text(encoding='utf-8')
    for i, iz in enumerate(('ve en_kopyasi(p, idx, gd)', 've (gk_dug(p, g, TK_CAGRI) >= 1000000) { ver bas_yazan',
                            've (gk_dug(p, idx, TK_VER) >= 1000000) ve yaprak_govde')):
        if kaynak.count(iz) != 1:
            raise ValueError(iz)
        k = d/'boz.kem'
        ll = d/'boz.ll'
        exe = d/'boz'
        k.write_text(kaynak.replace(iz, 've yanlış '+iz), encoding='utf-8', newline='')
        ll.write_text(kos('build/kurucu', '--llvm', '--tahliye', k), encoding='utf-8', newline='')
        kos('clang', '-O0', ll, RT, '-lm', '-o', exe)
        ir = kos(exe, '--llvm', ORNEK)
        sp.run(['opt', '-passes=verify', '-disable-output', '-'], input=ir.encode(),
               check=True, timeout=10)
        sonuc(d, ir, '-O3')
        if izler(ir) != tuple(i != j for j in range(3)):
            raise ValueError((iz, izler(ir)))
        try:
            kapi(d, exe)
        except ValueError as hata:
            if hata.args != (('Eksik üretim', izler(ir)),):
                raise
            print('KIRMIZI', i+1, hata, flush=True)
        else:
            raise ValueError('Bozma kaçtı')
        exe.unlink()
        ll.unlink()


if __name__ == '__main__':
    with tempfile.TemporaryDirectory(dir='build', prefix='boz276-') as td:
        boz(Path(td))
