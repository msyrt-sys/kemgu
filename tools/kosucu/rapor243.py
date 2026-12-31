"""Evre günlüklerini birleştir. Hataları süre kazancına dönüştürme."""
import argparse
from decimal import Decimal
from pathlib import Path

from evre233 import sirala

BASLIK = 'kapı\ttur\timaj_sn\taçılış_sn\tiş_sn\tkapanış_sn\ttoplam_sn\tkonuk\tseri\ttepe\tçıkış'


def denetle(ad, satir):
    isim, imaj, acilis, is_sn, kapanis, toplam, konuk, seri, tepe, kod = satir.split('\t')
    if ad != isim:
        raise ValueError(f'{ad} yerine {isim}')
    *parcalar, sure = map(Decimal, [imaj, acilis, is_sn, kapanis, toplam])
    # Beş sütun ayrı ayrı en çok yarım milisaniye yuvarlanır.
    if (not all(x.is_finite() for x in [*parcalar, sure]) or sure <= 0 or min(parcalar) < 0 or
            abs(sum(parcalar) - sure) > Decimal('0.0025')):
        raise ValueError(f'{ad} evre toplamı')
    if not (0 <= int(seri) <= int(konuk) and 0 <= int(tepe) <= min(2, int(konuk))
            and bool(int(konuk)) == bool(int(tepe))):
        raise ValueError(f'{ad} konuk sayısı')
    if kod not in ('0', '2'):
        raise ValueError(f'{ad} beklenmeyen make kodu {kod}')
    return sure, kod


def tablo(adlar, once, sonra):
    if len(adlar) != 30 or len(set(adlar)) != 30:
        raise ValueError('30 farklı kapı gerekli')
    yield BASLIK
    for ad in adlar:
        for kip, kok in [('önce', once), ('sonra', sonra)]:
            yol = kok / (ad + '.log')
            satirlar = yol.read_text(encoding='utf-8', errors='replace').splitlines()
            satir, = [s for s in satirlar if s.startswith(ad + '\t')]
            if satir != satirlar[-1]:
                raise ValueError(f'{ad} eksik son kayıt')
            denetle(ad, satir)
            yield satir.replace('\t', f'\t{kip}\t', 1)


def esli(satirlar):
    baslik, *veri = satirlar
    if baslik != BASLIK or len(veri) != 60:
        raise ValueError('Eksik ölçüm')
    sureler = {}
    for satir in veri:
        ad, tur, sayilar = satir.split('\t', 2)
        grup = sureler.setdefault(ad, {})
        if tur in grup or tur not in ('önce', 'sonra'):
            raise ValueError(f'{ad} geçersiz tur')
        grup[tur] = denetle(ad, ad + '\t' + sayilar)
    if len(sureler) != 30:
        raise ValueError('Eşlenmeyen ölçüm')
    return [(g['önce'][0], g['sonra'][0]) for g in sureler.values()
            if g['önce'][1] == g['sonra'][1] == '0']


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('once', type=Path)
    p.add_argument('sonra', type=Path)
    args = p.parse_args()
    satirlar = list(tablo([k for k, _ in sirala()], args.once, args.sonra))
    esli(satirlar)
    print(*satirlar, sep='\n')
