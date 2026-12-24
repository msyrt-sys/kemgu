"""Sabit planın her sapmasını numarası, kipi ve tanı çokluğuyla karşılaştır."""
from collections import Counter

from kapsam import TOHUM
from kos import KIP, tara
from uret import TUR, plan

# C91-001 (DT-MOD-001/002). İkinci modülün özel yapısı ilkine karışıyor.
# Sırasıyla eşit sayıda alan, sağda ve solda fazladan bir alan.
# Başka adımlarda, ayrık adlı kontrolde veya başka tanıda muafiyet yok.
ACIK = {
    0: 'T009,T009,T012,T017',
    1: 'T009,T009,T012,T012,T017',
    2: 'T009,T009,T012,T017,T017',
}


def beklenen(ds):
    sonuc = Counter()
    for no, d in enumerate(ds):
        if 'esad' not in d.adim:
            continue
        for kip in KIP:
            for asan in ([False, True] if kip == 'tahliye' and no % 97 == 0 else [False]):
                sonuc[no, d.adim, kip, asan, 'ret', ACIK[d.fark % 3]] += 1
    return sonuc


def karsilastir(ds, hata):
    bek = beklenen(ds)
    gelen = Counter((h['no'], tuple(h['adim']), h['kip'], h['asan'], k, v)
                    for h in hata for k, v in h['sapma'].items())
    return gelen - bek, bek - gelen


def main():
    ds = list(plan(TOHUM, TUR))
    if sum('esad' in d.adim for d in ds) != 68:
        raise ValueError('Sabit plandaki C91-001 kapsamı değişti')
    ozet, hata = tara(ds, 4)
    yeni, kapanan = karsilastir(ds, hata)
    print(ozet)
    for ad, kayit in [('Yeni sapma', yeni), ('Kapanan kayıt', kapanan)]:
        if kayit:
            print(ad, sum(kayit.values()), list(kayit)[:5])
    if yeni or kapanan:
        return 1
    print('DÖNÜŞÜM GEÇTİ. C91-001 için', len(hata), 'bilinen ret, 0 yeni, 0 kapanan.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
