"""T1–T5 için genel envantere ek olarak sıfır tavan zorunlu."""
from pathlib import Path
import sys

sys.path.insert(0, 'tools/kapi')
from guvensiz import TABAN, KOK, envanter, say

dizin = KOK / 'test/kullanici/tarayici'
tablo = dict(s.split('\t') for s in TABAN.read_text(encoding='utf-8').splitlines())
for der in ('kemgu', 'codegen'):
    kayitlar = envanter(KOK / 'build' / der, dizin)
    beklenen = {ad.split('/', 1)[1] for ad in tablo if ad.startswith('tarayici/')}
    if set(kayitlar) != beklenen:
        sys.exit(f'{der} eksik veya fazla tarayıcı kaydı {sorted(set(kayitlar) ^ beklenen)}')
    for ad, n in kayitlar.items():
        if n != 0 or tablo.get('tarayici/'+ad) != '0':
            sys.exit(f'{der} {ad} için sıfır tavan ihlali')
    print(f'{der} T1 {len(kayitlar)} kaynak sıfır tavan OK')
    ornekler = sorted((KOK / "tests/drivers/uygulama").glob("t4_*_test.kem"))
    ornekler.append(KOK / "tests/drivers/tarayici/olcum_t4.kem.in")
    for yol in ornekler:
        if say(KOK / "build" / der, yol):
            sys.exit(f"{der} {yol} sıfır tavan ihlali")
    print(f"{der} T4 {len(ornekler)} deneme sıfır tavan OK")
    yeni = sorted((KOK / "tests/drivers/uygulama").glob("t5_*_test.kem"))
    if not yeni:
        sys.exit("T5 örnekleri yok")
    for yol in yeni:
        if say(KOK / "build" / der, yol):
            sys.exit(f"{der} {yol} sıfır tavan ihlali")
    print(f"{der} T5 {len(yeni)} deneme sıfır tavan OK")
