"""Kabuk komutlarını Enter'dan sonraki seri isteme kadar ölç."""
import argparse
from pathlib import Path
from statistics import median
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'qemu'))

from dalga12_kahin import boot, wait_for
from fat_yazici import MERHABA
from surec_imaj import imajlar
from surec_kahin import SurecConsole
from uefi_kabuk_kahin import keys

PROMPT = b'KABUK_HAZIR\n'


def olc(c, metin, beklenen):
    for harf in metin:
        ad, shift = keys(harf)
        c.vurus(ad, 'shift' if shift else None)
    ilk = time.monotonic_ns()
    c.vurus('ret')
    yanit = wait_for(c.p, lambda: (b if (b := c.output()[len(c.expected):]).endswith(PROMPT) else None))
    sure = (time.monotonic_ns() - ilk) / 1e6
    assert yanit == beklenen + PROMPT, (metin, yanit)
    c.expected += yanit
    return sure


def kos(w, tekrar):
    usb, nvme, sata = imajlar(w, {})
    bas = time.monotonic_ns()
    with boot(w, usb[0], nvme, sata, ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        wait_for(p, lambda: seri.exists() and PROMPT in seri.read_bytes(), seconds=45)
        print(f'KABUK AÇILIŞ {(time.monotonic_ns() - bas) / 1e6:.1f} ms', flush=True)
        c = SurecConsole(w, q, p, seri)
        sureler = {'ls': [], 'cat': [], 'cp': []}
        for _ in range(tekrar):
            sureler['ls'].append(olc(c, 'ls /belgeler', b'not.txt\n'))
            sureler['cat'].append(olc(c, 'cat /merhaba.txt', MERHABA + b'\n'))
            sureler['cp'].append(olc(c, 'cp /merhaba.txt /ram/es', b''))
            c.run('cat /ram/es', MERHABA + b'\n')
            c.run('sil /ram/es')
        c.run('cp /yok /ram/es', b'HATA bulunamadi\n')
        c.shutdown()
    for ad, ms in sureler.items():
        print(f'KABUK {ad} ms {ms!r} medyan={median(ms):.3f}', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('dizin', type=Path)
    parser.add_argument('--tekrar', type=int, default=3)
    secim = parser.parse_args()
    if secim.tekrar < 1:
        parser.error('--tekrar pozitif olmalı')
    kos(secim.dizin.resolve(), secim.tekrar)
