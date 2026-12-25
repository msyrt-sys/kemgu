"""Sabit kopyaların koşu çıkışı ile dakikalık eğilim kararını birlikte oku."""
import argparse
import json
from pathlib import Path

from kabul_egilim import ISINMA, egilim
from egilim93 import degerlendir


def arm_karar(veri):
    # RAMFB masaüstü çekirdekte çalışır. Kullanıcı yığını uydurma.
    ilk = veri[0]
    alanlar = ['cekirdek_heap', 'bolge']
    if 'bos_cerceve' in ilk:
        alanlar.append('bos_cerceve')
    tur = 0
    for i, k in enumerate(veri, 1):
        if (k['tur'] != i or k['masa_tur'] <= tur or not 0 <= k['gecen_sn']-60*i < 60
                or not k['imaj'] or not k['oturum']
                or any(k[ad] != ilk[ad] for ad in ('imaj', 'oturum', 'pc'))
                or not 0 < k['bolge'] <= k['cekirdek_heap']):
            raise ValueError('ARM64 örnek sırası, imaj veya bellek tutarsız')
        tur = k['masa_tur']
    ornek = veri[ISINMA:]
    x = [k['gecen_sn']/60 for k in ornek]
    sonuc = {}
    for ad in alanlar:
        o = egilim(x, [k[ad] for k in ornek])
        b, pay = o['egim'], o['sinir']
        sonuc[ad] = dict(egim=b, alt=b-pay, ust=b+pay)
    # ARM kâhini her tur aynı durakta tam eşitlik ister.
    degisti = any(k[ad] != ilk[ad] for k in veri for ad in alanlar)
    durum = 'ÖLÇÜM YETERSİZ' if 'bos_cerceve' not in ilk else 'BÜYÜME GÖRÜLMEDİ'
    return dict(durum='KIRMIZI' if degisti else durum, ornek=len(ornek), dakikada=sonuc)


def rapor(d):
    ad = d.name
    dakika = 480 if ad in ('h', 'm') else 120
    desen = {'h': 'kabul87/*.jsonl', 'a': 'arm93-*.jsonl'}.get(ad, 'kabul89/*.jsonl')
    cikis = d/'sonuc.rc'
    rc = int(cikis.read_text(encoding='utf-8')) if cikis.exists() else None
    yollar = list((d/'build').glob(desen))
    if len(yollar) > 1:
        raise ValueError('Aynı kopyada birden fazla koşu var')
    veri = []
    if yollar:
        with yollar[0].open(encoding='utf-8') as f:
            veri = [json.loads(s) for s in f]
    n = len(veri)
    bilgi = dict(kopya=str(d), rc=rc, dakika=f'{n}/{dakika}',
                 gecen_sn=veri[-1]['gecen_sn'] if veri else 0)
    if yollar:
        bilgi['kayit'] = str(yollar[0])
    if rc is None:
        bilgi['durum'] = 'SONUÇ BEKLENİYOR' if (d/'run.log').exists() else 'BAŞLAMADI'
    elif rc or n != dakika:
        bilgi['durum'] = 'KIRMIZI'
    elif ad == 'a':
        bilgi.update(arm_karar(veri))
    else:
        if ad.isdecimal() and any(k.get('tohum') != int(ad) for k in veri):
            raise ValueError('Tohum uyuşmuyor')
        bilgi.update(degerlendir(veri, dakika))
    return bilgi


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('dizin', type=Path)
    kok = p.parse_args().dizin
    if not kok.is_dir():
        p.error('Koşu dizini bulunamadı')
    dizinler = [kok/ad for ad in ('h', 'm', 'a')]
    dizinler.extend(sorted(d for d in kok.iterdir() if d.is_dir() and d.name.isdecimal()))
    durumlar = set()
    for d in dizinler:
        try:
            sonuc = rapor(d)
        except (OSError, KeyError, ValueError, TypeError) as hata:
            sonuc = dict(kopya=str(d), durum='KIRMIZI', hata=str(hata))
        print(json.dumps(sonuc, ensure_ascii=False))
        durumlar.add(sonuc['durum'])
    if 'KIRMIZI' in durumlar:
        return 1
    return 0 if len(dizinler) == 6 and durumlar == {'BÜYÜME GÖRÜLMEDİ'} else 2


if __name__ == '__main__':
    raise SystemExit(main())
