"""olc.py -n 3 ve linux.py JSONL kayıtlarını karşılaştır."""
import json
from pathlib import Path
from statistics import median
import sys
from olc import AYGIT, BOY


def oku(ad, aygitlar):
    d = {}
    for satir in Path(ad).read_text(encoding='utf-8').splitlines():
        tur = json.loads(satir)
        a = tur[0]['ad']
        assert [(r['ad'], r['boy'], r['yon']) for r in tur] == [
            (a, n, y) for n in BOY for y in 'OY']
        for r in tur:
            assert sum(r['simge'].values()) == r['ham'] > 0
            d.setdefault((a, r['boy'], r['yon']), []).append(r)
    assert set(d) == {(a, n, y) for a in aygitlar for n in BOY for y in 'OY'}
    assert all(len(v) >= 3 and len(v) % 2 for v in d.values())
    return d


def rapor(once, sonra, linux):
    bas, son, lin = [oku(ad, AYGIT) for ad in (once, sonra, linux)]
    alan = ('ham', 'islem', 'oku', 'yaz', 'tur', 'us')
    print('aygıt', 'bayt', 'yön', *(ad+'_'+k for ad in ('önce', 'sonra') for k in alan),
          'Linux_ham', 'önce/Linux', 'sonra/Linux', 'iş_azalma_%', sep='\t')
    for k in bas:
        l = median(r['ham'] for r in lin[k])
        a, b = [[median(r[x] for r in grup[k]) for x in alan] for grup in (bas, son)]
        print(*k, *a, *b, l, f'{a[0]/l:.3f}', f'{b[0]/l:.3f}', f'{100*(1-b[1]/a[1]):.2f}', sep='\t')


if __name__ == '__main__':
    rapor(*sys.argv[1:])
