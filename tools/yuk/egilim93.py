"""H4/H5/H6. Canlı bayt ve kaynak serilerinin dakikalık kabul kararı."""
import argparse
import json
from pathlib import Path

from kabul_egilim import ISINMA, KAYNAKLAR, egilim, sureklilik

# İki yığın için 64 bayt/dk, bir sayfa için 4096/64 dk, bir tanıtıcı için bir saat.
DUYARLIK = dict(cekirdek_heap=64, cekirdek_net=64, kullanici_heap=64, bos_cerceve=64/4096,
                acik_fd=1/60, tcp_yuva=1/60, soket=1/60)
YON = dict(KAYNAKLAR, kullanici_heap=1)


def degerlendir(kayit, dakika):
    if dakika < 1 or len(kayit) != dakika:
        raise ValueError(f'Eksik koşu {len(kayit)}/{dakika}')
    once = None
    net = any('cekirdek_net' in k for k in kayit)
    for satir in kayit:
        sureklilik(once, satir)
        if 'kullanici_heap' in satir:
            n = satir['kullanici_heap']
            if type(n) is not int or n <= 0:
                raise ValueError('Geçersiz canlı kullanıcı baytı')
        if net:
            q, t, n = (satir.get(ad) for ad in ('cekirdek_qmp', 'tur_blok', 'cekirdek_net'))
            if any(type(v) is not int or v <= 0 for v in (q, t, n)) or q-t != n:
                raise ValueError('QMP ve kabuk bölgesi tutarsız')
        once = satir
    veri = kayit[ISINMA:]
    sonuc = {}
    yonler = dict(YON, cekirdek_net=1) if net else YON
    for ad, yon in yonler.items():
        if len(veri) < 3 or any(ad not in k for k in kayit):
            sonuc[ad] = dict(karar='ÖLÇÜM YETERSİZ')
            continue
        x = [k['gecen_sn']/60 for k in veri]
        o = egilim(x, [k[ad] for k in veri])
        b, pay = o['egim'], o['sinir']
        if yon*b > pay:
            durum = 'KIRMIZI'
        elif yon*b+pay >= DUYARLIK[ad]:
            durum = 'ÖLÇÜM YETERSİZ'
        else:
            durum = 'BÜYÜME GÖRÜLMEDİ'
        sonuc[ad] = dict(karar=durum, egim=b, alt=b-pay, ust=b+pay)
    kararlar = {s['karar'] for s in sonuc.values()}
    durum = next(k for k in ('KIRMIZI', 'ÖLÇÜM YETERSİZ', 'BÜYÜME GÖRÜLMEDİ') if k in kararlar)
    return dict(durum=durum, isinma=min(dakika, ISINMA), ornek=len(veri), dakikada=sonuc)


def oku(yol, dakika):
    with yol.open(encoding='utf-8') as f:
        return degerlendir([json.loads(s) for s in f], dakika)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('dosya', type=Path)
    p.add_argument('--dakika', type=int, default=480)
    a = p.parse_args()
    try:
        rapor = oku(a.dosya, a.dakika)
    except (ValueError, OSError) as hata:
        p.exit(1, f'KIRMIZI {hata}\n')
    print(json.dumps(rapor, ensure_ascii=False))
    raise SystemExit({'KIRMIZI': 1, 'ÖLÇÜM YETERSİZ': 2, 'BÜYÜME GÖRÜLMEDİ': 0}[rapor['durum']])
