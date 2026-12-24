"""Dakikalık kabul kaydında kaynak eğimi ve otokorelasyona dayanıklı belirsizlik."""
import argparse
import json
from math import isfinite, sqrt
from pathlib import Path
from statistics import fmean, linear_regression

KAYNAKLAR = {'cekirdek_heap': 1, 'bos_cerceve': -1, 'acik_fd': 1, 'tcp_yuva': 1, 'soket': 1}
ISINMA = 60


def egilim(x, y):
    # Doğrusal eğim ve aynı koşunun artıklarından Newey-West standart hatası.
    # Ardışık örnekler bağımsız sayılmıyor. Bartlett ağırlığı gecikmeyle azalır.
    n = len(x)
    b, a = linear_regression(x, y)
    orta = fmean(x)
    u = [(t-orta)*(v-(a+b*t)) for t, v in zip(x, y)]
    kare = sum((t-orta)**2 for t in x)
    gecikme = int(n**(1/3))
    varyans = sum(v*v for v in u)
    for k in range(1, gecikme+1):
        carpim = sum(l*r for l, r in zip(u, u[k:]))
        varyans += 2*(1-k/(gecikme+1))*carpim
    hata = sqrt(max(varyans, 0)*n/(n-2))/kare
    return {'egim': b, 'standart_hata': hata, 'sinir': 4*hata}


def sureklilik(once, satir):
    for ad in (*KAYNAKLAR, 'tur', 'konuk_ms', 'cpu_us', 'pid'):
        if type(satir.get(ad)) is not int or satir[ad] < 0:
            raise ValueError('Geçersiz sayaç '+ad)
    if not satir.get('oturum') or satir['tur'] != (once['tur']+1 if once else 1):
        raise ValueError('Eksik örnek veya oturum')
    # Duvar saati ayarlanabilir. Süreyi konağın monoton sayacından denetle.
    t = satir.get('gecen_sn')
    if type(t) not in (float, int) or not isfinite(t) or not 0 <= t-60*satir['tur'] < 60:
        raise ValueError('Örnek dakika aralığı dışında')
    if once and (satir['oturum'] != once['oturum'] or satir['konuk_ms'] <= once['konuk_ms']
                 or satir['cpu_us'] < once['cpu_us'] or satir['pid'] != once['pid']):
        raise ValueError('Konuk veya masaüstü yeniden başladı')


def karar(kayit, dakika):
    if dakika < 1 or len(kayit) != dakika:
        raise ValueError(f'Eksik koşu {len(kayit)}/{dakika}')
    once = None
    for satir in kayit:
        sureklilik(once, satir)
        once = satir
    if dakika <= ISINMA:
        return {'durum': 'KISA', 'ornek': dakika}
    veri = kayit[ISINMA:]
    if len(veri) < 3:
        raise ValueError('Isınma sonrası en az üç örnek gerekli')
    x = [k['tur'] for k in veri]
    olcum = {ad: egilim(x, [k[ad] for k in veri]) for ad in KAYNAKLAR}
    sorun = [ad for ad, yon in KAYNAKLAR.items() if yon*olcum[ad]['egim'] > olcum[ad]['sinir']]
    return {'durum': 'KIRMIZI' if sorun else 'YEŞİL', 'sorun': sorun,
            'ornek': len(veri), 'isinma': ISINMA, 'tur_basina': olcum}


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('dosya', type=Path)
    p.add_argument('--dakika', type=int, default=1440)
    a = p.parse_args()
    try:
        with a.dosya.open(encoding='utf-8') as f:
            sonuc = karar([json.loads(s) for s in f], a.dakika)
    except (OSError, ValueError) as hata:
        p.exit(1, f'KIRMIZI {hata}\n')
    print(json.dumps(sonuc, ensure_ascii=False))
    raise SystemExit(int(sonuc['durum'] == 'KIRMIZI'))
