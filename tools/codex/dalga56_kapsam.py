"""İki derleyicinin eşit ve eksiksiz QEMU taramalarını tabloya dönüştür."""
from collections import Counter
from pathlib import Path
import argparse
import json
import re


def oku(log):
    turlar = {}
    for satir in log.read_text(encoding='utf-8').splitlines():
        if satir.startswith('KAPSAM56 '):
            _, arac, veri = satir.split(' ', 2)
            assert arac not in turlar, arac
            turlar[arac] = json.loads(veri)
    assert set(turlar) == {'kemgu', 'codegen'} and turlar['kemgu'] == turlar['codegen']
    tablo = turlar['kemgu']
    assert set(tablo) == {str(p) for d in ('cg_korpus', 'ornekler')
                          for p in Path('test', d).glob('*.kem')}
    return tablo


def sinif(s):
    if re.match(r'%.* = type ', s):
        return 'yapı tanımı'
    if s.startswith('define '):
        return 'define ' + s.split()[1]
    if s.startswith('@.str.'):
        return '@.str'
    s = re.sub(r'^%\d+ = ', '', s)
    if s.startswith('call '):
        m = re.search(r'@[^ (]+', s)
        return 'call ' + (m[0] if m else s.split()[1])
    if s.startswith(('alloca ', 'load ', 'store ')):
        return ' '.join(s.split()[:2]).rstrip(',')
    return s.split()[0]


def rapor(once, sonra=None):
    turlar = {'Önce': oku(once)}
    if sonra:
        turlar['Sonra'] = oku(sonra)
    print('# Dalga 56 · x86-64 konuk kabul ölçümü\n')
    print('Her .kem ayrı bir derleme birimidir. Konakta `build/codegen --llvm --mimari x86_64-none` '
          'çalışır. Ön uç tanısı ve 64 KiB giriş sınırı ayrıca sayılır. Geri kalan her dosyayı '
          'Spark üzerinde iki ayrı QEMU konuğunda C ve self-host ile kurulan `ir.elf` okur. '
          'Kabul, ELF yazımının başarıyla tamamlanmasıdır. Yürütme doğrulaması ayrı korpustadır. '
          'Ret sütununda aracın durduğu ilk satırın başı veya bağlanamayan çağrı görünür.\n')
    print('Tekrar için `bash tests/drivers/dalga54.sh kapsam 56 > build/tarama.log` ve '
          '`python3 tools/codex/dalga56_kapsam.py build/tarama.log` kullanın. '
          'İkinci günlük verilirse aynı kaynak kümesini karşılaştırır.\n')
    for ad, t in turlar.items():
        print(f'## {ad}\n')
        kabul = list(t.values()).count('kabul')
        ir = [s for s in t.values() if not s.startswith(('ön uç ', 'IR >'))]
        print(f'{kabul}/{len(t)} kabul (%{100*kabul/len(t):.2f}). Giriş sınırındaki IR için '
              f'{kabul}/{len(ir)} (%{100*kabul/len(ir):.2f}). '
              f'Ön uç reddi {sum(s.startswith("ön uç ") for s in t.values())}, '
              f'boyut sınırı {sum(s.startswith("IR >") for s in t.values())}.\n')
        print('| İlk engel | Program |\n|---|---:|')
        for k, n in Counter(sinif(s) for s in ir if s != 'kabul').most_common(10):
            print(f'| `{k}` | {n} |')
        print()
    print('## Dosyalar\n')
    print('| Kaynak | ' + ' | '.join(turlar) + ' |')
    print('|---|' + '---|' * len(turlar))
    for f in sorted(turlar['Önce']):
        hucreler = [t[f].replace('|', '&#124;').replace('`', '&#96;') for t in turlar.values()]
        print('| `' + f + '` | `' + '` | `'.join(hucreler) + '` |')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('once', type=Path)
    p.add_argument('sonra', type=Path, nargs='?')
    rapor(**vars(p.parse_args()))
