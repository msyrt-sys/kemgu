"""Altın tabloyu yazmadan iki derleyicinin konak satırlarını karşılaştır."""
from argparse import Namespace
import subprocess as sp
import sys
from lig import sinirla

sys.path.insert(0, 'tools/altin')
import sonuc
from yapi import yapilar


def dene(taban, yeni):
    if sonuc.KONAK != 'arm64':
        raise ValueError('ARM64 konak gerekli')
    kaynaklar = sonuc.kaynaklar
    yollar = list(kaynaklar())
    dis = {p for p in yollar if p.stem in sonuc.X86}
    if len(dis) != len(sonuc.X86) or len(dis) != 5:
        raise ValueError(dis)
    for p in sorted(dis):
        a, b = [sonuc.derle(i, p, '--tip-atla', '--mimari', 'x86_64') for i in (taban, yeni)]
        if not b or a != b:
            raise ValueError(p)
        sp.run(['clang', '-target', 'x86_64-unknown-none', '-mgeneral-regs-only',
                '-Wno-override-module', '-x', 'ir', '-c', '-', '-o', '/dev/null'],
               input=b.encode(), check=True, timeout=30)
        print(p, 'IR aynı, yalnız nesne', flush=True)

    def olc(ikili):
        a = Namespace(derleyici=ikili, isci=2)
        # Dalga 204 gibi yalnız yabancı yürütmeleri ayır. Yapı ölçümü tam kalır.
        try:
            sonuc.kaynaklar = lambda: (p for p in yollar if p not in dis)
            veri = sonuc.sonuclar(a)
        finally:
            sonuc.kaynaklar = kaynaklar
        return sonuc.metin(veri + yapilar(a))

    once, sonra = olc(taban), olc(yeni)
    if sonuc.karsilastir(once, sonra, taban):
        raise ValueError('Derleyiciler farklı')
    print(len(sonra.splitlines())-1, 'konak ve yapı satırı eşit')


if __name__ == '__main__':
    sinirla()
    dene(*sys.argv[1:])
