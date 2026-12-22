"""Self-host x86 kabuğunun açılış hedefini konuk TSC medyanıyla ölç."""
import argparse
from pathlib import Path
from statistics import median

from sure_takimi import kaydet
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
    if not cekisme:
        assert konuk < a.esik, f'konuk medyanı {konuk:.1f} ms, hedef < {a.esik:.1f} ms'
    kaydet('calistir_dalga27_acilis', f'çekişme={cekisme}' if cekisme else '', f'{konuk:.1f} ms')
