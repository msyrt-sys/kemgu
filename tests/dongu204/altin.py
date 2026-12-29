"""ARM64 alt küme kontrolü. Yabancı çalışma satırları karşılaştırmaya girmez."""
from argparse import Namespace
from pathlib import Path
import subprocess as sp
import sys

from lig import sinirla, oku

sys.path.insert(0, "tools/altin")
import sonuc
from yapi import yapilar


def dene(ikili):
    assert sonuc.KONAK == "arm64"
    a = Namespace(derleyici=ikili, isci=2, tablo=sonuc.TABLO, yenile=False)
    once = oku(a.tablo)
    sonuc.onden_denetle(once, a)
    yollar = list(sonuc.kaynaklar())
    dis = {p for p in yollar if p.stem in sonuc.X86}
    assert len(dis) == len(sonuc.X86) == 5
    for yol in sorted(dis):
        ir = sonuc.derle(ikili, yol, "--tip-atla", "--mimari", "x86_64")
        sp.run(["clang", "-target", "x86_64-linux-gnu", "-O3", "-Wno-override-module",
                "-x", "ir", "-c", "-", "-o", "/dev/null"], input=ir.encode(), check=True, timeout=30)
        print("Yalnız nesne", yol, flush=True)
    # Kaynak karmaları ön denetimde karşılaştırıldı. Kalan yapı ölçümleri tam.
    asil = sonuc.kaynaklar
    try:
        sonuc.kaynaklar = lambda: (p for p in yollar if p not in dis)
        veri = sonuc.sonuclar(a)
    finally:
        sonuc.kaynaklar = asil
    veri += yapilar(a)
    satir = []
    for s in once.splitlines():
        t = s.split("\t")
        if Path(t[0]) in dis and t[2] == "çalışma":
            continue
        satir.append(s)
    assert len(once.splitlines()) - len(satir) == len(dis)
    assert not sonuc.karsilastir("\n".join(satir)+"\n", sonuc.metin(veri), a.tablo)
    print(len(veri), "konak ve yapı satırı aynı")


if __name__ == "__main__":
    sinirla()
    dene(sys.argv[1])
