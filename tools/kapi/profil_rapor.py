"""Seri kabuk örneklerini aynı çekirdek ELF'inin işlev aralıklarına yerleştir."""

import argparse
from bisect import bisect_right
from collections import Counter
from pathlib import Path
import re
import subprocess


def rapor_oku(veri):
    """Son tamamlanmış profil kaydını döndür."""
    raporlar = []
    ornekler = None
    beklenen = 0
    for satir in veri.splitlines():
        if baslik := re.fullmatch(rb'PROFIL (\d+)', satir):
            beklenen = int(baslik[1])
            if beklenen > 4096:
                raise ValueError('Profil sayısı tablo kapasitesini aşıyor')
            ornekler = []
            if beklenen == 0:
                raporlar.append(ornekler)
        elif pc := re.fullmatch(rb'PROFIL_PC (\d+)', satir):
            if ornekler is None or len(ornekler) >= beklenen:
                raise ValueError('Başlıksız veya fazla profil adresi')
            ornekler.append(int(pc[1]))
            if len(ornekler) == beklenen:
                raporlar.append(ornekler)
    if not raporlar or ornekler is not raporlar[-1]:
        raise ValueError('Son profil kaydı eksik veya yok')
    return ornekler


def say(elf, adresler, kayma=0):
    cikti = subprocess.check_output(['llvm-readelf', '--symbols', '--wide', elf],
                                    encoding='utf-8')
    islevler = {}
    for satir in cikti.splitlines():
        alan = satir.split(maxsplit=7)
        if len(alan) == 8 and alan[3] == 'FUNC' and alan[6].isdigit():
            bas = int(alan[1], 16) + kayma
            boy = int(alan[2], 0)
            if boy > 0 and (bas not in islevler or boy > islevler[bas][0]):
                islevler[bas] = boy, alan[7]
    if not islevler:
        raise ValueError('ELF dosyasında boyutu bilinen işlev yok')
    baslar = sorted(islevler)
    sonuc = Counter()
    for adres in adresler:
        i = bisect_right(baslar, adres) - 1
        if i >= 0:
            bas = baslar[i]
            boy, ad = islevler[bas]
            if adres - bas < boy:
                sonuc[ad] += 1
                continue
        sonuc['[sembolsuz]'] += 1
    return sonuc


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('elf', type=Path)
    p.add_argument('seri', type=Path)
    p.add_argument('--kayma', type=lambda s: int(s, 0), default=0)
    args = p.parse_args()
    adresler = rapor_oku(args.seri.read_bytes())
    print(f'Örnek sayısı: {len(adresler)}')
    print('Örnek\tPay\tİşlev')
    for ad, adet in say(args.elf, adresler, args.kayma).most_common():
        print(f'{adet}\t{adet/len(adresler):.1%}\t{ad}')


if __name__ == '__main__':
    main()
