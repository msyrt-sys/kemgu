"""Sekiz saatlik H6 kabulünde tur başına konuk işini ölç."""
import argparse
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic, sleep

from masa108 import kesinti
from pxe107 import konuk, sizinti
from yas115 import BOY, bellek_bekle, izle
from yuk.kabul_egilim import egilim
from yuk.masa108 import Kopma, karar, komut, tekrar, toparla, tur


def degerlendir(kayit, dakika):
    sonuc = karar(kayit, dakika)
    x = [r['tur'] for r in kayit]
    if any(type(r['komut']) is not int or r['komut'] <= 0 or r['adim'] != 39 for r in kayit):
        raise ValueError('Eksik komut sayacı veya eksik masaüstü turu')
    sonuc['gecikme_ms_dakika'] = egilim(x, [r['gecikme_ms'] for r in kayit])
    # Kaynak kapısıyla aynı dört standart hata. Konak yükü sonucu değiştirmez.
    is_yuku = egilim(x, [r['komut'] for r in kayit])
    sonuc['egilim']['komut'] = is_yuku
    if is_yuku['egim'] > is_yuku['sinir']:
        sonuc['sorun'].append('komut')
        sonuc['durum'] = 'KIRMIZI'
    return sonuc


def oturum(s, dakika):
    def ornek():
        once = sum(s.say.oku())
        bas = monotonic()
        try:
            r = tur(s, BOY)
        except Kopma:
            tekrar(lambda: toparla(s))
            raise
        r.update(gecikme_ms=round((monotonic()-bas)*1000, 2), komut=sum(s.say.oku())-once)
        return r

    tekrar(lambda: komut(s, 'sistem durum', b'KAYNAK surec fd soket 0 0 0\n'))
    if tekrar(lambda: komut(s, 'ls /ram')).split(b'ls /ram\n')[-1] != b'KABUK_HAZIR\n':
        raise ValueError('Kabul için boş /ram gerekli')
    for _ in range(2):
        tekrar(ornek)
    kayit = []
    bas = monotonic()
    for i in range(1, dakika+1):
        sleep(max(0, bas+i*60-monotonic()))
        yuk = os.getloadavg()[0]
        r = tekrar(ornek)
        r.update(sn=monotonic()-bas, tur=i, kopma=s.kopma, yuk=yuk)
        print(json.dumps(r), flush=True)
        if r['sn'] >= (i+1)*60 or (kayit and r['ms'] <= kayit[-1]['ms']):
            raise ValueError('Dakika kaçtı veya konuk saati geri döndü')
        kayit.append(r)
    dogrula(kayit, dakika)


def dogrula(kayit, dakika):
    sonuc = degerlendir(kayit, dakika)
    print(json.dumps(sonuc, ensure_ascii=False), flush=True)
    if sonuc['sorun']:
        raise ValueError('Artan iş veya kaynak tüketimi '+str(sonuc['sorun']))
    # PXE deneyi onuncu turda ilk kez 1 KiB ekler. Kısa prova için
    # her turda ekle ki üç dakikada da bozuk kayıt gerçekten büyüsün.
    if dakika >= 60:
        sizinti(kayit)
    else:
        bozuk = [dict(r, heap=r['heap']+1024*r['tur']) for r in kayit]
        assert 'heap' in degerlendir(bozuk, dakika)['sorun']
        print('Kısa provada 1 KiB/tur sızıntısı yakalandı')


def sinama():
    kayit = [dict(tur=i, sn=i*60+8, ms=i*60000, heap=1024, cerceve=11, fd=0, soket=0,
                  yuk=60, adim=39, gecikme_ms=8000+4*i, komut=100000) for i in range(1, 481)]
    dogrula(kayit, 480)
    dogrula(kayit[:3], 3)
    for k in ('komut', 'heap'):
        boz = [dict(r, **{k: r[k]+r['tur']}) for r in kayit]
        assert degerlendir(boz, 480)['sorun'] == [k]
    for k in ('komut', 'adim', 'ms'):
        boz = kayit[:-1]+[dict(kayit[-1], **{k: 0})]
        try:
            degerlendir(boz, 480)
        except ValueError:
            continue
        raise AssertionError(k)
    print('H6 480 kayıt, yük 60, sabit iş, artan iş, sızıntı ve eksik örnek OK')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--dakika', type=int, default=480)
    p.add_argument('--denetle', action='store_true')
    a = p.parse_args()
    sinama()
    if not a.denetle:
        if a.dakika < 3:
            p.error('En az üç dakika gerekli')
        bellek_bekle()
        with TemporaryDirectory(dir='build', prefix='s115-') as td:
            with konuk(Path(td).resolve()/'ana', kip=BOY, oturum_ac=izle) as (s, adres):
                kesinti(s, adres)
                oturum(s, a.dakika)
                assert s.kopma >= 2
        print('H6', a.dakika, 'dakika OK')
