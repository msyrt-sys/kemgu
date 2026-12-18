"""Üç açılışın doğrulanmış Dalga 55 ve 56 korpus günlüklerini karşılaştır."""
import argparse
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory

from dalga55_olcum import KORPUS, birlestir, konak_ms, olcumler
from dalga56_korpus import RED, kaynaklar

ARACLAR = ('build/kemgu', 'build/codegen')


def eski_olcum():
    once = {}
    for satir in Path('docs/drivers/dalga55_olcum.md').read_text(encoding='utf-8').splitlines():
        if not satir.startswith('| ') or satir.startswith(('| Kaynak', '| ---')):
            continue
        ad, boy, derle, kos, konak, oran = satir.strip('| ').split(' | ')
        if ad in once:
            raise ValueError(ad)
        once[ad] = (boy, derle, kos, konak, oran)
    if set(once) != {p.stem for p in KORPUS}:
        raise ValueError('Dalga 55 tablosu eksik')
    return once


def medyan(deger, yollar, sutun):
    return ' / '.join(f'{median(deger[d, p.stem][sutun] for p in yollar):g}' for d in ARACLAR)


def rapor(w, dosyalar):
    once = eski_olcum()
    yeni = kaynaklar(w)
    turlar = []
    if len({p.resolve() for p in dosyalar}) != 3:
        raise ValueError('Üç ayrı koşum gerekli')
    for p in dosyalar:
        veri = p.read_text(encoding='utf-8')
        turlar.append(olcumler(veri) | olcumler(veri, yeni, 56, len(RED)))
    sonuc = birlestir(turlar)
    print('''# Dalga 56 · Konukta derleme ve çalışma

Spark, x86-64 QEMU TCG. İkili değerler C / self-host sırasındadır.
Her konuk süresi üç ayrı açılışın medyanıdır. Çözünürlük 10 ms.
Derleme, .kem → IR → ELF için iki çocuk sürecini, boruyu ve FAT yazımını
kapsar. Çalışma, yeni süreç başlatma, çıktı kaydı ve beklemeyi içerir.
ELF'e metin, dizi ve bölge çalışma zamanı bağlandığından boy büyüdü.
İki araç kendi çalışma paketini üretti. Her araç için üç açılışta
boyun sabitliği, IR, stdout ve çıkış kodu sınandı.

Konak süresi aynı kaynağın yerel ARM64 clang -O0 ikilisiyle 11 çalıştırma
medyanıdır. Süreç ve çıktı maliyeti dahildir. Son sütun konuk çalışma
süresinin konak süresine oranıdır. Farklı mimariler, TCG ve disk maliyeti
bu orana dahildir. İki tıklık ölçümde bir tık fark %50 eder.

## Ortak 12 program

[Dalga 55](dalga55_olcum.md) satırları eski ölçümü, 56 satırları yeni
koşumu gösterir. Eski tek boy değeri iki araç için aynıdır.
''')
    for grup, yollar in enumerate((KORPUS, yeni)):
        if grup:
            print(f'\n## Yeni {len(yollar)} program\n')
        print('Medyan ELF boyu', medyan(sonuc, yollar, 0), 'bayt, derleme',
              medyan(sonuc, yollar, 1), 'ms, çalışma', medyan(sonuc, yollar, 2), 'ms.\n')
        print('| Kaynak | Dalga | ELF B | Derleme ms | Çalışma ms | Konak ms | Konuk / konak |')
        print('|---|---:|---:|---:|---:|---:|---:|')
        for p in yollar:
            ad = p.stem
            if not grup:
                boy, derle, kos, konak, oran = once[ad]
                print(f'| {ad} | 55 | {boy} | {derle} | {kos} | {konak} | {oran} |')
            ms = konak_ms(w, p)
            boy, derle, kos = (medyan(sonuc, [p], i) for i in range(3))
            oran = ' / '.join(f'{sonuc[d, ad][2]/ms:.1f}' for d in ARACLAR)
            print(f'| {ad} | 56 | {boy} | {derle} | {kos} | {ms:.4f} | {oran} |')
    print('''
## Tekrar üretim

```sh
for i in 1 2 3; do
    make -f tests/drivers/Makefile.drivers dalga55-korpus dalga56-korpus >build/p$i.log 2>&1 || exit $?
done
python3 -B tools/codex/dalga56_olcum.py build/p{1,2,3}.log
```''')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('gunluk', nargs=3, type=Path)
    with TemporaryDirectory(dir='build') as tmp:
        rapor(Path(tmp), ap.parse_args().gunluk)
