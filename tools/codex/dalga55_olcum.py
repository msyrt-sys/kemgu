"""dalga55-korpus günlüğünden iki derleyicili ölçüm tablosu üret."""
import argparse
from pathlib import Path
from statistics import median
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter_ns

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tests/qemu'))
from dalga55_korpus import KORPUS, konak


def olcumler(gunluk, korpus=KORPUS, dalga=55, ret=2):
    deger = {}
    for satir in gunluk.splitlines():
        if satir.startswith(f'D{dalga} build/'):
            _, d, ad, boy, derle, kos = satir.split()
            anahtar = d, ad
            if d not in ('build/kemgu', 'build/codegen') or anahtar in deger or int(boy) <= 4096 or min(int(derle), int(kos)) <= 0:
                raise ValueError(satir)
            deger[anahtar] = int(boy), int(derle)*10, int(kos)*10
    for d in ('build/kemgu', 'build/codegen'):
        if gunluk.splitlines().count(f'DALGA{dalga} KORPUS OK {d} {len(korpus)} program {ret} ret') != 1:
            raise ValueError(f'{d} son doğrulama yok')
        if {ad for k, ad in deger if k == d} != {p.stem for p in korpus}:
            raise ValueError(f'{d} eksik veya farklı korpus')
    return deger


def birlestir(turlar):
    if len(turlar) % 2 != 1:
        raise ValueError('Tek sayıda koşum gerekli')
    ozet = {}
    for anahtar in turlar[0]:
        boy, derle, kos = zip(*(tur[anahtar] for tur in turlar))
        if len(set(boy)) != 1:
            raise ValueError(f'{anahtar} koşumlar arasında ELF boyu değişti')
        ozet[anahtar] = boy[0], median(derle), median(kos)
    return ozet


def konak_ms(w, p):
    kod, cikti = konak(w, p)
    sureler = []
    for _ in range(11):
        bas = perf_counter_ns()
        r = subprocess.run([w / p.stem], capture_output=True, timeout=5)
        sureler.append((perf_counter_ns() - bas) / 1e6)
        if (r.returncode, r.stdout, r.stderr) != (kod, cikti, b''):
            raise ValueError(p)
    return median(sureler)


def tablo(w, deger):
    print('| Kaynak | ELF B | Derleme ms | Çalışma ms | Konak ms | Konuk / konak |')
    print('| --- | ---: | ---: | ---: | ---: | ---: |')
    for p in KORPUS:
        ms = konak_ms(w, p)
        boy, d, k = deger['build/kemgu', p.stem]
        ikinci, ds, ks = deger['build/codegen', p.stem]
        if ikinci != boy:
            boy = f'{boy} / {ikinci}'
        print(f'| {p.stem} | {boy} | {d} / {ds} | {k} / {ks} | {ms:.4f} | {k/ms:.1f} / {ks/ms:.1f} |')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('gunluk', type=Path, nargs='+')
    args = parser.parse_args()
    with TemporaryDirectory(dir='build') as tmp:
        turlar = [olcumler(p.read_text(encoding='utf-8')) for p in args.gunluk]
        tablo(Path(tmp), birlestir(turlar))
