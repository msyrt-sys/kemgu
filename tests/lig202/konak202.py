"""Dört yerine beş x86 programı olan tabanda yalnız konak altın sonuçlarını denetle."""
import argparse
from pathlib import Path
import sys

from olc import lig

sys.path.insert(0,'tools/altin')
import sonuc
from yapi import yapilar


def dene(a):
    if sonuc.KONAK != 'arm64':
        raise ValueError('Yalnız ARM64')
    eski = lig.oku(sonuc.TABLO)
    kaynaklar = sonuc.kaynaklar
    dis = {p.as_posix() for p in kaynaklar() if p.stem in sonuc.X86}
    if len(dis) != len(sonuc.X86):
        raise ValueError(dis)

    def yasak(*args):
        raise ValueError('Yabancı yürütme yasak')

    sonuc.x86_kos = yasak
    sonuc.kaynaklar = lambda: (p for p in kaynaklar() if p.as_posix() not in dis)
    try:
        veri = sonuc.sonuclar(a) + yapilar(a)
    finally:
        sonuc.kaynaklar = kaynaklar
    print(len(veri),'konak ölçümü. Yürütülmeyenler',sorted(dis))
    # Sadece kaynak karması değişmemiş x86 yürütme satırlarını koru.
    koru = {}
    for s in eski.splitlines()[1:]:
        satir = s.split('\t')
        if satir[0] not in dis:
            continue
        if satir[1] != '=' and satir[1] != sonuc.ozet(Path(satir[0]).read_bytes()):
            raise ValueError(s)
        if satir[2] == 'çalışma':
            if satir[4] != 'boş' or satir[0] in koru:
                raise ValueError(s)
            satir[4] = sonuc.ozet(b'')
            satir[1] = sonuc.ozet(Path(satir[0]).read_bytes())
            koru[satir[0]] = satir
    if koru.keys() != dis:
        raise ValueError(koru)
    yeni = sonuc.metin(veri + list(koru.values()))
    sonuc.onden_denetle(yeni,a)
    if not sonuc.karsilastir(eski,yeni,sonuc.TABLO):
        return
    ek = set(yeni.splitlines()) - set(eski.splitlines())
    beklenen = {(f'test/cg_korpus/cg_{ad}.kem',kip)
                for ad in ('dongu_baslik','vek194_temel') for kip in ('çalışma','bölge','yapı')}
    if (len(ek) != len(beklenen) or len(yeni.splitlines()) != len(eski.splitlines()) + len(ek)
            or [s for s in yeni.splitlines() if s not in ek] != eski.splitlines()
            or {(s.split('\t')[0],s.split('\t')[2]) for s in ek} != beklenen):
        raise ValueError('Beklenmeyen fark')
    if not a.onay:
        sys.exit('Yalnız tabanın altı yeni satırı. Yazılmadı.')
    lig.yaz(sonuc.TABLO,yeni)


if __name__=='__main__':
    lig.sinirla()
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--onay',action='store_true')
    p.set_defaults(derleyici='build/codegen',isci=2)
    dene(p.parse_args())
