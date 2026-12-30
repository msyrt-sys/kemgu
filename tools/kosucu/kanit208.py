"""Taban ve güncel ağaçta kapı, senaryo ve bozma çokluklarını karşılaştır."""
import argparse
from collections import Counter
from io import BytesIO
import json
from pathlib import Path
import re
import runpy
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory

KOK = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(KOK/'tools/kapi'), str(KOK/'tests/qemu')]
from kayit_denetimi import alt_make_ulasimi, kapi
from make_tarifleri import tarifleri_oku
from parca208 import beklenen

ENVANTER = 'docs/drivers/codex158_envanter.tsv'


def adlar(kok):
    t = tarifleri_oku(kok)
    alt = tarifleri_oku(kok, 'Makefile', 'tests/drivers/Makefile.drivers')
    kapilar = Counter(ad for ad in alt_make_ulasimi(t, alt) if kapi(ad))
    # 167'nin gerçek make çağrılarından çözdüğü adları, tekrarlarıyla say.
    tarifler = runpy.run_path(str(KOK/'tests/drivers/senaryo167/denetle.py'))['tarifler']
    mk = '\n'.join(p.read_text(encoding='utf-8') for p in sorted((kok/'tests/drivers/mk').glob('*.mk')))
    senaryolar = Counter(tarifler(mk))
    bozma = Counter()
    for satir in (kok/ENVANTER).read_text(encoding='utf-8').splitlines()[1:]:
        betik, _, hedef, bolum, kalip, yeni, adet, kapi_adi, takim, _, _ = satir.split('\t')
        # Satır numarası kimlik değildir. Aynı metnin yinelenmesini koru.
        if takim == 'tam':
            bozma[betik, hedef, bolum, kalip, yeni, adet, kapi_adi] += 1
    return dict(kapi=kapilar, senaryo=senaryolar, bozma=bozma)


def karsilastir(once, sonra):
    for tur in ('kapi', 'senaryo', 'bozma'):
        eski, yeni = once[tur], sonra[tur]
        ek = Counter(['calistir_takim208']) if tur == 'kapi' else Counter()
        if not eski or eski + ek != yeni:
            raise ValueError(f'{tur} eksik: {eski + ek - yeni}, fazla: {yeni - (eski + ek)}')
        print(tur, sum(eski.values()), '→', sum(yeni.values()), 'tekil', len(yeni))


def gunluk(kapi, metin):
    def ayni(bekle, gor):
        if Counter(bekle) != Counter(gor):
            raise ValueError(f'{kapi} kayıt farkı: {bekle} / {gor}')

    secim = ()
    if kapi == 'arm_ag':
        n, = re.findall(r'ARM ağ, kabuk ve masaüstü, ([12]) farklı imaj', metin)
        secim = ('c', 'self')[:int(n)]
    if kapi == 'boru':
        ayni(('dolu', 'zincir', 'yon', 'abi', 'betik', 'metin'),
             re.findall(r'^BORU OK (\S+)$', metin, re.M))
    if kapi == 'ps2':
        ayni(range(1, 11), list(map(int, re.findall(r'Süreç OVMF ekran-ps2 #(\d+):', metin))))
    if kapi == 'akis184':
        secim = 'abcde'
    ayni(beklenen(kapi, secim), re.findall(rf'^PARCA208 {kapi} (\S+) \d+\.\d+$', metin, re.M))
    print(kapi, 'günlük tam')


def arm56(once, sonra):
    def programlar(metin):
        sayi, = re.findall(r'^DALGA56 ARM OK \S+ \S+ (\d+)$', metin, re.M)
        isimler = re.findall(r'^ARM56 (\S+ \S+) \d+ \d+$', metin, re.M)
        if not isimler or len(isimler) != int(sayi) or len(set(isimler)) != len(isimler):
            raise ValueError('ARM56 kayıt sayısı tutarsız')
        return Counter(isimler)
    eski, yeni = programlar(once), programlar(sonra)
    if eski != yeni:
        raise ValueError(f'ARM56 eksik {eski-yeni}, fazla {yeni-eski}')
    print('ARM56 program adları eşit', len(eski))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--taban', required=True)
    p.add_argument('--gunluk', nargs=2, action='append', default=[], metavar=('GRUP', 'DOSYA'))
    p.add_argument('--arm56', nargs=2, type=Path, metavar=('ÖNCE', 'SONRA'))
    a = p.parse_args()
    dizin = KOK/'build/kanit208'
    dizin.mkdir(parents=True, exist_ok=True)
    # Yalnız karşılaştırılacak tarifleri ve envanteri aç. Dal ve indeks değişmez.
    veri = subprocess.check_output(['git', 'archive', '--format=tar', a.taban, '--',
                                    'Makefile', 'tests/drivers/Makefile.drivers',
                                    'tests/drivers/mk', ENVANTER], cwd=KOK)
    with TemporaryDirectory(dir=dizin) as td, tarfile.open(fileobj=BytesIO(veri)) as arsiv:
        for uye in arsiv:
            if uye.isfile():
                yol = Path(td)/uye.name
                yol.parent.mkdir(parents=True, exist_ok=True)
                yol.write_bytes(arsiv.extractfile(uye).read())
        once = adlar(Path(td))
    sonra = adlar(KOK)
    for ad, tablo in (('once', once), ('sonra', sonra)):
        with (dizin/(ad+'.tsv')).open('w', encoding='utf-8', newline='') as f:
            for tur, adlar_ in tablo.items():
                for isim, n in sorted(adlar_.items()):
                    print(tur, json.dumps(isim, ensure_ascii=False), n, sep='\t', file=f)
    karsilastir(once, sonra)
    if a.arm56:
        arm56(*(y.read_text(encoding='utf-8', errors='replace') for y in a.arm56))
    for kapi_adi, yol in a.gunluk:
        gunluk(kapi_adi, Path(yol).read_text(encoding='utf-8', errors='replace'))


if __name__ == '__main__':
    main()
