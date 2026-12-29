"""ARM64 konak karşılaştırması. Dört yabancı yürütme kaydı sabit tutulur."""
import argparse
from pathlib import Path
import sys

from lig import sinirla

sys.path.insert(0,'tools/altin')
import sonuc
from yapi import yapilar


def konak(a):
    if sonuc.KONAK!='arm64':
        raise ValueError('Bu alt küme ARM64 içindir')
    once=sonuc.TABLO.read_text(encoding='utf-8')
    kaynaklar=sonuc.kaynaklar
    dis={p.as_posix() for p in kaynaklar() if p.stem in sonuc.X86}
    if len(dis)!=4:
        raise ValueError(dis)

    def yasak(*args):
        raise ValueError('Yabancı yürütme yasak')

    # Yalnız yürütme atlanır. Aynı kaynakların yapı satırları ölçülür.
    sonuc.x86_kos=yasak
    sonuc.kaynaklar=lambda:(p for p in kaynaklar() if p.as_posix() not in dis)
    try:
        veri=sonuc.sonuclar(a)+yapilar(a)
    finally:
        sonuc.kaynaklar=kaynaklar
    print(len(veri),'konak ölçümü. Yürütülmeyenler',sorted(dis))
    koru=[]
    for l in once.splitlines()[1:]:
        satir=l.split('\t')
        if satir[0] in dis and satir[2]=='çalışma':
            if satir[4]!='boş':
                raise ValueError(l)
            satir[4]=sonuc.ozet(b'')
            satir[1]=sonuc.ozet(Path(satir[0]).read_bytes())
            koru.append(satir)
    if len(koru)!=4:
        raise ValueError(koru)
    yeni=sonuc.metin(veri+koru)
    sonuc.onden_denetle(yeni,a)
    if not sonuc.karsilastir(once,yeni,sonuc.TABLO):
        return
    izin={'stdlib/kripto/cekirdek/sifre_cekirdek.kem',
          'test/check_korpus/tc166_04_vektor_donusum_red.kem'}
    for x,y in zip(once.splitlines(),yeni.splitlines(),strict=True):
        if x==y:
            continue
        u,v=x.split('\t'),y.split('\t')
        if u[0] not in izin or u[0]!=v[0] or u[2:]!=v[2:]:
            raise ValueError('Beklenmeyen fark '+x)
    if not a.onay:
        sys.exit('Yalnız kaynak karması farkı. Yazılmadı.')
    sonuc.TABLO.write_bytes(yeni.encode('utf-8'))


if __name__=='__main__':
    sinirla()
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--onay',action='store_true')
    p.set_defaults(derleyici='build/codegen',isci=2)
    konak(p.parse_args())
