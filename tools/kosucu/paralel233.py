"""İki bağımsız alt sınama için make, CPU ve bellek sınırlarını birlikte uygula."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess
import sys

from kabul import agirliklar, istek
from bellek import KONAK_YEDEK, tablo_oku
from kaynak import konak


def isci_sayisi(ad, cpu, bos):
    pay, mib = istek(ad, agirliklar(), tablo_oku())
    return 2 if min(cpu, pay) >= 2 and bos >= KONAK_YEDEK + mib else 1


# [D-1118] İlk değer istenen kapasite, ikincisi ileti sayısıdır.
# Sınırdaki gönderme tamamlanır. Bir fazlası üç saniyenin tamamında bekler.
OLCULER = ((0, 16, 0), (0, 17, 124), (-5, 16, 0), (-5, 17, 124),
           (1, 1, 0), (1, 2, 124), (40, 40, 0), (40, 41, 124))


def kanal(yol):
    hata = []
    for kapasite, adet, beklenen in OLCULER:
        kod = subprocess.run(['timeout', '3', yol, str(kapasite), str(adet)]).returncode
        if kod != beklenen:
            hata.append(f'{yol.name} kapasite={kapasite} ileti={adet}: çıkış {kod} ({beklenen} beklenir)')
    return hata


def kanallar(dizin, adet):
    with ThreadPoolExecutor(adet) as havuz:
        sonuc = havuz.map(kanal, [dizin / 'kanal', dizin / 'cekirdek_kanal'])
        return [s for grup in sonuc for s in grup]


if __name__ == '__main__':
    ad, *ek = sys.argv[1:]
    adet = isci_sayisi(ad, *konak())
    if ek:
        dizin, sinir = ek
        adet = min(adet, int(sinir))
        hatalar = kanallar(Path(dizin), adet)
        if hatalar:
            sys.exit('\n'.join(hatalar))
        print(f'Kanal {2*len(OLCULER)} koşu, {adet} işçi')
    else:
        print(adet)
