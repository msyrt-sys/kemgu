"""Self-host x86 kabuğunun açılış hedefini konuk TSC medyanıyla ölç."""
import argparse
from pathlib import Path
from statistics import median

from acilis_karar import sessizi_bekle
from acilis_suresi import olc


def olcum(dizin, tekrar):
    satirlar = [olc(dizin) for _ in range(tekrar)]
    host, konuk, cekisme = zip(*satirlar)
    print(f'DALGA27_ACILIS host={median(host):.1f} konuk={median(konuk):.1f} '
          f'çekişme={max(cekisme)}', flush=True)
    return median(konuk), max(cekisme)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('dizin', type=Path)
    p.add_argument('--tekrar', type=int, default=5)
    p.add_argument('--esik', type=float, default=420)
    a = p.parse_args()
    konuk, cekisme = olcum(a.dizin.resolve(), a.tekrar)
    if konuk >= a.esik and cekisme:
        sessizi_bekle(1200)
        konuk, _ = olcum(a.dizin.resolve(), a.tekrar)
    assert konuk < a.esik, f'konuk medyanı {konuk:.1f} ms, hedef < {a.esik:.1f} ms'
