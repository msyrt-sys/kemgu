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


def olcumler(gunluk):
    deger = {}
    for satir in gunluk.splitlines():
        if satir.startswith('D55 build/'):
            _, d, ad, boy, derle, kos = satir.split()
            anahtar = d, ad
            if anahtar in deger or int(boy) <= 4096 or min(int(derle), int(kos)) <= 0:
                raise ValueError(satir)
            deger[anahtar] = int(boy), int(derle)*10, int(kos)*10
    for d in ('build/kemgu', 'build/codegen'):
        if f'DALGA55 KORPUS OK {d} {len(KORPUS)} program 2 ret' not in gunluk:
            raise ValueError(f'{d} son doğrulama yok')
        if {ad for k, ad in deger if k == d} != {p.stem for p in KORPUS}:
            raise ValueError(f'{d} eksik veya farklı korpus')
    return deger


def tablo(w, deger):
    print('| Kaynak | ELF B | Derleme ms | Çalışma ms | Konak ms | Konuk / konak |')
    print('| --- | ---: | ---: | ---: | ---: | ---: |')
    for p in KORPUS:
        kod, cikti = konak(w, p)
        sureler = []
        for _ in range(11):
            bas = perf_counter_ns()
            r = subprocess.run([w / p.stem], capture_output=True, timeout=5)
            sureler.append((perf_counter_ns() - bas) / 1e6)
            if (r.returncode, r.stdout, r.stderr) != (kod, cikti, b''):
                raise ValueError(p)
        ms = median(sureler)
        boy, d, k = deger['build/kemgu', p.stem]
        ikinci, ds, ks = deger['build/codegen', p.stem]
        if ikinci != boy:
            raise ValueError(f'{p} ELF boyu farklı')
        print(f'| {p.stem} | {boy} | {d} / {ds} | {k} / {ks} | {ms:.4f} | {k/ms:.1f} / {ks/ms:.1f} |')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('gunluk', type=Path)
    args = parser.parse_args()
    with TemporaryDirectory(dir='build') as tmp:
        tablo(Path(tmp), olcumler(args.gunluk.read_text(encoding='utf-8')))
