"""T1–T3 için genel envantere ek olarak sıfır tavan zorunlu."""
from pathlib import Path
import sys

sys.path.insert(0, 'tools/kapi')
from guvensiz import TABAN, KOK, envanter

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
