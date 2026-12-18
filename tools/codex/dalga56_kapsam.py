"""İki derleyicinin eşit ve eksiksiz QEMU taramalarını tabloya dönüştür."""
from collections import Counter
from pathlib import Path
import argparse
import json
import re
import subprocess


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
    # Kapanış ayracında sonlanan eski tanıya ancak giriş noktası gerçekten
    # yoksa bu adı ver. Geçerli main gövdesindeki bir reddi gizleme.
    for ad, durum in tablo.items():
        if durum == '}':
            ir = subprocess.check_output(['build/codegen', '--llvm', '--mimari', 'x86_64-none', ad])
            assert not re.search(rb'^define .*@main\(', ir, re.M), ad
            tablo[ad] = 'main yok'
    return tablo


def sinif(s):
    if re.match(r'%.* = type ', s):
        return 'yapı tanımı'
    if s.startswith('define '):
        return 'define ' + s.split()[1]
    if s.startswith('@.str.'):
        return '@.str'
    s = re.sub(r'^%\d+ = ', '', s)
    if s == 'main yok' or s.startswith('call void asm '):
        return 'main yok' if s == 'main yok' else 'call asm'
    if s.startswith('call '):
        m = re.search(r'@[^ (]+', s)
        return 'call ' + (m[0] if m else s.split()[1])
    if s.startswith(('alloca ', 'load ', 'store ')):
        return ' '.join(s.split()[:2]).rstrip(',')
    return s.split()[0]


def rapor(once, sonra=None, dalga=56):
    turlar = {'Önce': oku(once)}
    if sonra:
        turlar['Sonra'] = oku(sonra)
    print(f'# Dalga {dalga} · x86-64 konuk kabul ölçümü\n')
    print('Her .kem ayrı bir derleme birimidir. Konakta `build/codegen --llvm --mimari x86_64-none` '
          'çalışır. Ön uç tanısı ve boyut nedeniyle atlanan girdiler ayrıca sayılır. Geri kalan her dosyayı '
          'Spark üzerinde iki ayrı QEMU konuğunda C ve self-host ile kurulan `ir.elf` okur. '
          'Kabul, ELF yazımının başarıyla tamamlanmasıdır. Yürütme doğrulaması ayrı korpustadır. '
          'Ret sütununda aracın durduğu ilk satırın başı veya bağlanamayan çağrı görünür.\n')
    if dalga == 57 and sonra:
        print('[Öz derleme ve bellek](dalga57_olcum.md) · [Hız karşılaştırması](dalga57_yazmac.md)\n')
        print('Her iki mimaride ilk yazılabilir küresel tanımında ret alındı. '
              'ELF₁ üretilemediği için sabit nokta sınanamadı.\n')
    print('Tekrar için `bash tests/drivers/dalga54.sh kapsam 56 > build/tarama.log` ve '
          f'`python3 tools/codex/dalga56_kapsam.py --dalga {dalga} build/tarama.log` kullanın. '
          'İkinci günlük verilirse aynı kaynak kümesini karşılaştırır.\n')
    for ad, t in turlar.items():
        print(f'## {ad}\n')
        kabul = list(t.values()).count('kabul')
        ir = [s for s in t.values() if not s.startswith(('ön uç ', 'IR >'))]
        print(f'{kabul}/{len(t)} kabul (%{100*kabul/len(t):.2f}). Konuğa verilen IR için '
              f'{kabul}/{len(ir)} (%{100*kabul/len(ir):.2f}). '
              f'Ön uç reddi {sum(s.startswith("ön uç ") for s in t.values())}, '
              f'boyut sınırı {sum(s.startswith("IR >") for s in t.values())}.\n')
        print('| İlk engel | Program |\n|---|---:|')
        for k, n in Counter(sinif(s) for s in ir if s != 'kabul').most_common(10):
            print(f'| `{k}` | {n} |')
        print()
    if sonra:
        ilk, son = ({ad for ad, durum in t.items() if durum == 'kabul'} for t in turlar.values())
        print('## Değişim\n')
        print(f'{len(son - ilk)} yeni kabul, {len(ilk - son)} kayıp. '
              f'Tüm kaynaklarda fark {100*(len(son)-len(ilk))/len(turlar["Önce"]):+.2f} yüzde puan.\n')
        assert not ilk - son, sorted(ilk - son)
        if dalga == 57:
            assert 5*len(son) > 3*len(turlar['Sonra']), 'Kabul %60 üzerinde olmalı'
            assert not any(v.startswith('IR >') for v in turlar['Sonra'].values())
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
    p.add_argument('--dalga', type=int, default=56)
    rapor(**vars(p.parse_args()))
