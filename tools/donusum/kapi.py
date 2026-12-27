"""Sabit planın her türevi özgün programın sonucunu vermeli. Bilinen ret kaydı yok (C91-001 D-1044 ile kapandı)."""
from kapsam import TOHUM
from kos import tara
from uret import TUR, plan


def karar(ds, ozet, hata):
    """Kapının çıkış kodu. Aynı özel yapı adını iki dosyaya koyan türevler planda kalmalı."""
    if sum('esad' in d.adim for d in ds) != 68:
        raise ValueError('Sabit plandaki eş adlı özel yapı kapsamı değişti')
    print(ozet)
    if hata:
        print('Sapma', len(hata), [(h['no'], h['adim'], h['kip'], h['asan'], dict(h['sapma'])) for h in hata[:5]])
        return 1
    print('DÖNÜŞÜM GEÇTİ.', len(ds), 'türev, 0 sapma.')
    return 0


def main():
    ds = list(plan(TOHUM, TUR))
    return karar(ds, *tara(ds, 4))


if __name__ == '__main__':
    raise SystemExit(main())
