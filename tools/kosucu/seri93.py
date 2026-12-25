"""Aynı seri konsolda iki bağımsız 24 saatlik kabul. Hedefi operatör verir."""
import argparse
from contextlib import ExitStack
import json
from pathlib import Path
import secrets
import sys

from kabul87_kos import baglan, kos
from egilim93 import oku


def sira(dizin, dakika, calistir):
    # Kesintisiz süre şartı yüzünden iki yarım oturum birleştirilemez.
    # Sonuç ancak konuk kapanış denetiminden ve dosya kapandıktan sonra yayımlanır.
    for ad in ('masa', 'hizmet'):
        son = dizin/f'{ad}-{dakika}.jsonl'
        if not son.exists():
            yeni = dizin/f'{ad}-{dakika}-{secrets.token_hex(8)}.kismi'
            print('BAŞTAN', ad, yeni, flush=True)
            with yeni.open('x', encoding='utf-8') as f:
                sonuc = calistir(ad, f)
            if sonuc['durum'] == 'KIRMIZI':
                raise ValueError(f'{ad} kaynak eğilimi kırmızı {sonuc}')
            oku(yeni, dakika)
            yeni.rename(son)
        else:
            print('TAMAMLANMIŞ', ad, son, flush=True)
        rapor = oku(son, dakika)
        print(ad, json.dumps(rapor, ensure_ascii=False), flush=True)
        yield rapor['durum']


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--seri', required=True)
    p.add_argument('--ssh', required=True)
    p.add_argument('--indir', required=True)
    p.add_argument('--dizin', type=Path, required=True)
    p.add_argument('--dakika', type=int, default=1440)
    a = p.parse_args()
    if a.dakika < 1:
        p.error('Süre pozitif olmalı')
    a.dizin.mkdir(parents=True, exist_ok=True)
    with ExitStack() as yigin:
        # Seri hattı yalnız eksik bir aşama varsa aç.
        seri = None

        def calistir(ad, f):
            nonlocal seri
            if seri is None:
                log = yigin.enter_context(Path(f.name).with_suffix('.seri').open('x', encoding='utf-8'))
                seri = yigin.enter_context(baglan(a.seri, log))
            return kos(seri, f, a.dakika, a.ssh, a.indir, masa=ad == 'masa')

        kararlar = list(sira(a.dizin, a.dakika, calistir))
    if 'KIRMIZI' in kararlar:
        return 1
    return 2 if 'ÖLÇÜM YETERSİZ' in kararlar else 0


if __name__ == '__main__':
    sys.exit(main())
