"""Ortak hazırlıktan sonra ayrı yazma alanlarında çalışan kâhinler."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import shutil
from time import monotonic

from calisma_dizini import calisma_dizini


def dogrula(beklenen, biten):
    if not beklenen or Counter(beklenen) != Counter(biten) or len(set(beklenen)) != len(beklenen):
        raise ValueError(f'Parçalar uyuşmuyor: {beklenen!r}, biten {biten!r}')


def birlikte(kapi, isler):
    """İstisna ve eksik sonuç üst kapıyı düşürür. Tek işte de aynı parçalar koşar."""
    adet = int(os.environ.get('KEMGU_208_IS', '1'))
    if adet not in (1, 2):
        raise ValueError('Bir ya da iki işçi gerekli')

    def kos(ad):
        bas = monotonic()
        sonuc = isler[ad]()
        if sonuc is not None:
            raise ValueError(f'{ad} beklenmeyen sonuç: {sonuc!r}')
        print(f'PARCA208 {kapi} {ad} {monotonic()-bas:.3f}', flush=True)
        return ad

    adlar = tuple(isler)
    if adet == 1:
        biten = list(map(kos, adlar))
    else:
        with ThreadPoolExecutor(adet) as havuz:
            biten = list(havuz.map(kos, adlar))
    dogrula(adlar, biten)


def ayri_disk(w, islev):
    # Değişmez EFI, çekirdek ve programlar kopyalanır. Disk, VARS,
    # QMP, UART ve fsck dosyaları hiçbir başka işle paylaşılmaz.
    with calisma_dizini(prefix='p208-') as td:
        hedef = Path(td)
        shutil.copyfile(w/'k.elf', hedef/'k.elf')
        for ad in ('esp', 'kullanici'):
            shutil.copytree(w/ad, hedef/ad)
        return islev(hedef)
