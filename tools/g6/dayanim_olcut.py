"""H5 seri sözleşmesi. QEMU ve kayıtlı SOL verisi aynı denetimden geçer."""
from collections import namedtuple
import re

Ornek = namedtuple('Ornek', 't cekirdek_heap kullanici_heap surec tcp_acik tcp_biten hata')
DESEN = re.compile(rb'DAYANIM ' + b' '.join(ad.encode()+rb'=([0-9]{1,19})' for ad in Ornek._fields))
KISA = 32
# kem_blok_olustur: yük + bölge başlığı + malloc başlığı, 16 bayta hizalı.
BLOK = ((65536 + 24 + 16 + 15)//16)*16


def cozumle(satir):
    es = DESEN.fullmatch(satir.rstrip(b'\r\n'))
    if not es or not satir.endswith(b'\n'):
        raise ValueError('yarım veya bozuk DAYANIM satırı')
    return Ornek(*map(int, es.groups()))


def egim(zaman, veri):
    # En küçük kareler, ms yerine bayt/s. Büyük zaman damgalarında da tam sayı toplamları.
    n = len(veri)
    x = sum(zaman)
    pay = n*sum(t*y for t, y in zip(zaman, veri))-x*sum(veri)
    return 1000*pay/(n*sum(t*t for t in zaman)-x*x)


def denetle(ornekler):
    if len(ornekler) < 20:
        raise ValueError('en az 20 örnek gerekli')
    for o in ornekler:
        if o.hata or not o.cekirdek_heap:
            raise ValueError(f't={o.t} hata={o.hata} çekirdek={o.cekirdek_heap}')
    for a, b in zip(ornekler, ornekler[1:]):
        if b.t <= a.t or b.tcp_biten < a.tcp_biten:
            raise ValueError('saat veya TCP sayacı geriledi')
    veri = ornekler[len(ornekler)//5:]
    if veri[-1].tcp_biten <= veri[0].tcp_biten:
        raise ValueError('ısınma sonrası TCP ilerlemedi')
    sonuc = [f'örnek={len(ornekler)}', f'tcp={veri[-1].tcp_biten}']
    zaman = [o.t for o in veri]
    for ad, tavan in (('cekirdek_heap', 32 << 20), ('kullanici_heap', 8 << 20)):
        ys = [getattr(o, ad) for o in veri]
        ham = egim(zaman, ys)
        # Ham veri ve tepe tüm blokları içerir. İkinci ölçümde her
        # farktan en yakın tam bölge bloğunu çıkar, küçük artışları biriktir.
        taban = [0]
        for once, sonra in zip(ys, ys[1:]):
            fark = sonra-once
            if ad == 'cekirdek_heap':
                fark = (fark+BLOK//2) % BLOK-BLOK//2
            taban.append(taban[-1]+fark)
        alt = egim(zaman, taban)
        bilgi = f'{ad} tepe={max(ys)} eğim={ham:.2f} taban={alt:.2f}'
        if max(ys) > tavan:
            raise ValueError('tepe sınırı: '+bilgi)
        if ham > 12288 or alt > 16:
            raise ValueError('eğilim: '+bilgi)
        sonuc.append(bilgi)
    return ' '.join(sonuc)
