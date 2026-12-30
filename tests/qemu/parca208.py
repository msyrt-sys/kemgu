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


def beklenen(kapi, secim=()):
    if kapi in ('kurulum', 'kurulum_imaj'):
        return ('arm', 'x86')
    if kapi == 'boru':
        temel = ('ortak', 'abi', 'betik', 'metin')
        ek = ('elf54', 'korpus55', 'korpus56', 'kesir57', 'derle57')
        return temel + (ek if os.environ.get('KEMGU_QEMU_SMP', '1') == '1' else ())
    if kapi == 'ps2':
        return ('1', '2', '6')
    if kapi == 'arm_ag':
        return ('token', 'llvm', *(tur+'-'+ad for ad in secim for tur in ('ag', 'kabuk', 'masa')))
    if kapi == 'akis184':
        return ('masaustu', *(ad for kod, ad in (('b', 'yer'), ('c', 'kemgu'), ('c', 'ir'),
                ('c', 'y'), ('e', 'indir')) if kod in secim))
    raise ValueError(f'Bilinmeyen parça grubu {kapi}')


def ps2_turlari():
    parcalar = ((1, 1), (2, 4), (6, 5))
    dogrula(range(1, 11), [i for bas, n in parcalar for i in range(bas, bas+n)])
    return parcalar


def birlikte(kapi, isler, secim=(), *, son=None):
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
    # İş dağıtıcısının kendisinde unutulan parçayı da yakala.
    dogrula(beklenen(kapi, secim), adlar)
    # İki işçiyi kendi içinde kullanan alt deney diğerleri bitince başlar.
    grup = [ad for ad in adlar if ad != son]
    if adet == 1:
        biten = list(map(kos, grup))
    else:
        with ThreadPoolExecutor(adet) as havuz:
            biten = list(havuz.map(kos, grup))
    if son is not None:
        biten.append(kos(son))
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
