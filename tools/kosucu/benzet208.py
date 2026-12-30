"""Aynı bağımlılık grafını eski ve yeni emir sırasıyla, takım başlatmadan karşılaştır."""
import argparse
from pathlib import Path

from bellek import tablo_oku
from kabul import BELLEK_TAVANI, TOPLAM, agirliklar, agirlikli_kapasite, istek
from harita208 import harita
from make_tarifleri import onkosul_agaci, tarifleri_oku
from siniflar import KOK
from sureler import TAKIM_TABANI, takim_tohumu
from takim182 import benzet
from uzun_once import sirali_hedefler


def tarama(t, kokler):
    gorulen = set()
    sira = []

    def gez(ad):
        if ad in gorulen or ad not in t:
            return
        gorulen.add(ad)
        for on in t[ad].onkosullar:
            gez(on)
        sira.append(ad)

    for ad in kokler:
        gez(ad)
    return {ad: i for i, ad in enumerate(sira)}


def karsilastir(t, sure, yuva, yeni):
    # Şemsiyenin kapsadığı alt make, kendi duvar süresiyle tek iş.
    # Alt tarifleri ikinci kez ekleme. Yuva bekleyen kabuk da iş tutar.
    kokler, sirali = sirali_hedefler(t, None, sure=sure if yeni else None, yuva=yuva, yeni=yeni)
    if sorted(kokler) != sorted(sirali):
        raise ValueError('Hedef çokluğu değişti')
    # Ölçüm koşucusu kesinti önkoşulunu ilk taramanın arkasına taşır.
    if yuva > 1 and 'kesinti93' in sure:
        sirali = (*sirali[:yuva], 'kesinti93', *sirali[yuva:])
    sira = tarama(t, sirali)
    bellek, plan = tablo_oku(), agirliklar()
    on = {k: (onkosul_agaci(t, k) & sure.keys()) - {k} for k in sure}
    kaynak = {k: istek(k, plan, bellek, yeni=yeni) for k in sure}
    return benzet(sure, on, kaynak, yuva, agirlikli_kapasite(BELLEK_TAVANI),
                  yuva_tut=True, oncelik=sira)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('taban', nargs='?', type=Path, default=TAKIM_TABANI)
    p.add_argument('--eski-is', type=int, default=3)
    p.add_argument('--dakika', type=float, default=74)
    a = p.parse_args()
    t = tarifleri_oku(KOK)
    if not a.taban.is_file():
        p.error(f'Süre tablosu bulunamadı: {a.taban}')
    tablo = list(harita(t, takim_tohumu(a.taban, yeni=False), {}))
    if eksik := [ad for ad, sn, *_ in tablo if sn is None]:
        p.error('Ölçülmemiş kapılar: ' + ' '.join(eksik))
    sure = {ad: sn for ad, sn, *_ in tablo if sn}
    # Yalnız 208 ile eklenen denetim eski koşumun iş yüküne girmez.
    taban = {k: sn for k, sn in sure.items() if k != 'calistir_takim208'}
    yeni = {k: sn for k, sn in takim_tohumu(a.taban).items() if k in sure}
    if yeni.keys() != sure.keys():
        p.error('Kök süreleri eksik')
    eski = karsilastir(t, taban, a.eski_is, False)
    print(f'{len(sure)} iş, {sum(sure.values()):.2f} sn, {TOPLAM} CPU payı, {BELLEK_TAVANI} MiB')
    print(f'Eski J={a.eski_is}: {eski/60:.2f} dk, {a.dakika:g} dk ile fark {eski/60-a.dakika:+.2f} dk')
    for j in sorted({a.eski_is, 4, 6, 8, 10, 12}):
        once = karsilastir(t, taban, j, False)
        sabit = karsilastir(t, sure, j, True)
        sonra = karsilastir(t, yeni, j, True)
        print(f'J={j} eski {once/60:.2f}, yeni sıra {sabit/60:.2f}, ölçümlü yeni {sonra/60:.2f} dk')


if __name__ == '__main__':
    main()
