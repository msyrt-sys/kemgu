"""ARM QEMU süreç başlangıcından ilk seri kabuk istemine kadar geçen süre."""
import argparse
from pathlib import Path
from statistics import median

from ag_arm_derle import derle
from arm_kabuk_parite import ISTEM
from arm_ramfb_kahin import kabuk_ac
from calisma_dizini import calisma_dizini


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--tekrar', type=int, default=3)
    p.add_argument('--azami-ms', type=float)
    a = p.parse_args()
    if a.tekrar < 1 or (a.azami_ms is not None and a.azami_ms <= 0):
        p.error('tekrar ve süre sınırı pozitif olmalı')
    with calisma_dizini(prefix='arm-acilis-') as dizin:
        w = Path(dizin)
        for d in ('kemgu', 'codegen'):
            imaj = derle(w/d, Path('build')/d, Path('build/kem_os_comb.kem'))
            sureler = []
            for i in range(a.tekrar):
                with kabuk_ac(w/f'{d}-{i}', imaj) as (c, q, sure):
                    assert c.seri.read_bytes().count(ISTEM) == 1
                    assert q.call('query-status')['running']
                    sureler.append(sure)
            sonuc = median(sureler)
            print(f'ARM ACILIS {d} ms {[round(s,1) for s in sureler]} medyan={sonuc:.1f}', flush=True)
            if a.azami_ms is not None:
                assert sonuc <= a.azami_ms, (d, sonuc, a.azami_ms)


if __name__ == '__main__':
    main()
