"""Her sürümün JSON satırlarından TCG komutlarını ve Linux oranını çıkar."""
import json
from pathlib import Path
from statistics import median
import sys

from olc251 import SATIR


def oku(p):
    xs = [json.loads(l) for l in Path(p).read_text(encoding='utf-8').splitlines()]
    assert [k for k, _, _ in xs] == SATIR, p
    assert all(v == sum(t.values()) and v > 0 for _, v, t in xs), p
    return {k: v for k, v, _ in xs}


def rapor(taban, bir, iki, uc, *linux):
    turlar = [oku(p) for p in (taban, bir, iki, uc)]
    dis = [oku(p) for p in linux]
    assert len(dis) >= 3 and len(dis) % 2 == 1
    print('işlem', 'taban', 'tur1', 'tur2', 'tur3', 'azalma_%', 'linux_min', 'linux_ortanca',
          'linux_maks', 'taban/linux', 'son/linux', sep='\t')
    for k in SATIR:
        a, b, c, d = [t[k] for t in turlar]
        l = [t[k] for t in dis]
        m = median(l)
        tamam = k not in ('ext2-5000-olustur','ext2-5000-sil')
        print(k, a, b, c, d, f'{100*(1-d/a):.2f}' if tamam else 'RET', min(l), m, max(l),
              f'{a/m:.2f}' if tamam else '-', f'{d/m:.2f}' if tamam else '-', sep='\t')


if __name__ == '__main__':
    rapor(*sys.argv[1:])
