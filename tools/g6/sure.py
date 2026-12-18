"""Son SOL açılışının seri alım ve konuk aşama sürelerini JSON olarak yaz."""
import argparse
from datetime import datetime
import json
from pathlib import Path
import re

from rapor import parcalar

ISARETLER = {
    b'KEMGU EFI GIRIS': 'efi',
    b'KEMGU EFI TFTP BASLA': 'indirme_bas',
    b'KEMGU EFI TFTP BITTI': 'indirme_son',
    b'KEMGU EFI ONBELLEK ISABET': 'onbellek',
    b'KEMGU EFI AG IMZA OK': 'imza',
    b'KEMGU EFI SONRASI': 'devir',
    b'KEMGU ACILIS': 'acilis',
    b'KEMGU DONANIM SON': 'rapor',
    b'KABUK_HAZIR': 'istem',
}


def satirlar(yol):
    kalan = bytearray()
    once = None
    for damga, veri in parcalar(yol):
        if not isinstance(damga, str):
            raise ValueError('Zaman damgalı JSONL gerekli')
        an = datetime.fromisoformat(damga)
        if an.tzinfo is None or (once and an < once):
            raise ValueError('Geçersiz SOL zaman sırası')
        once = an
        # Satırın son baytının alındığı anı kullan.
        *tam, son = veri.split(b'\n')
        for satir in tam:
            kalan.extend(satir)
            yield an, bytes(kalan).removesuffix(b'\r')
            kalan.clear()
        kalan.extend(son)


def olc(yol):
    seri, tsc, hiz = {}, {}, None
    for an, satir in satirlar(yol):
        ad = ISARETLER.get(satir)
        if ad == 'efi' or (ad == 'acilis' and 'acilis' in seri):
            seri, tsc, hiz = {}, {}, None
        if 'istem' in seri:
            continue
        if ad:
            if ad == 'istem' and 'acilis' not in seri:
                continue
            seri[ad] = an
        elif m := re.fullmatch(rb'ACILIS_TSC (\w+) (\d+)', satir):
            ad, deger = m[1].decode(), int(m[2])
            if ad in tsc or (tsc and deger < next(reversed(tsc.values()))):
                raise ValueError('Geçersiz konuk sayacı')
            tsc[ad] = deger
        elif m := re.fullmatch(rb'ACILIS_CEVRIM_MS (\d+)', satir):
            hiz = int(m[1])

    if 'acilis' not in seri or 'istem' not in seri:
        raise ValueError('Son açılış tamamlanmadı')
    sonuc = {'seri_ms': {}, 'konuk_ms': {}}
    for a, b in zip(seri, list(seri)[1:]):
        sonuc['seri_ms'][a + '_' + b] = round((seri[b]-seri[a]).total_seconds()*1000, 3)
    if hiz:
        for a, b in zip(tsc, list(tsc)[1:]):
            sonuc['konuk_ms'][a + '_' + b] = round((tsc[b]-tsc[a])/hiz, 3)
    return sonuc


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('gunluk', type=Path, help='sol.py veya SeriKosucu JSONL dosyası')
    a = p.parse_args()
    try:
        print(json.dumps(olc(a.gunluk), ensure_ascii=False, indent=2))
    except (ValueError, OSError, KeyError, TypeError, OverflowError):
        p.exit(1, 'SOL aşamaları okunamadı. Zaman damgalarını ve son açılışı denetleyin.\n')
