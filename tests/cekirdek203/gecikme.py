"""Ctrl+C yazımından isteme kadar konak süresi. Taban ve aday sırası dönüşür."""
from pathlib import Path
from statistics import median
import sys
from tempfile import TemporaryDirectory
from time import monotonic_ns

from arm_ramfb_kahin import kabuk_ac
from kesme111 import ELF, ISTEM, SON
from surec_elf import derle


def olc(w, imaj, elf):
    sure = {}
    with kabuk_ac(w, imaj, True, dosyalar={'bin': {ELF+'.elf': elf}},
                  ek=('-no-reboot', '-smp', '1', '-device', 'virtio-keyboard-device')) as (s, _, _):
        for ad in ('hesap', 'boru', 'ham', 'dolu'):
            islem = 'hesap' if ad == 'dolu' else ad
            s.yaz(f'baslat {ELF} {islem}\n'.encode())
            s.bekle(f'KESME {islem.upper()}\n'.encode())
            veri = b'x'*6000+b'\x03' if ad == 'dolu' else b'\x03'
            son = {'ham': b'HAM 3\n'+ISTEM, 'dolu': b'HATA seri girdi dolu\n'+SON}.get(ad, SON)
            bas = monotonic_ns()
            s.yaz(veri)
            s.bekle(son, sure=40)
            sure[ad] = (monotonic_ns()-bas)/1e6
            s.komut('sonuc', b'7\n' if ad == 'ham' else b'143\n')
    return sure


if __name__ == '__main__':
    if not __debug__ or len(sys.argv) != 3:
        raise SystemExit('gecikme.py TABAN.img ADAY.img')
    with TemporaryDirectory(dir='build', prefix='ctrl203-') as td:
        w = Path(td).resolve()
        derle('build/codegen', Path('tests/qemu/kesme111.kem'), w/'kesme.elf', arm=True)
        elf = (w/'kesme.elf').read_bytes()
        grup = [[], []]
        for i in range(11):
            for j in (i % 2, 1-i % 2):
                r = olc(w/f'q{i}-{j}', Path(sys.argv[j+1]).resolve(), elf)
                grup[j].append(r)
                print(i, j, r, flush=True)
        for ad in grup[0][0]:
            print(ad, 'ms', *(median(x[ad] for x in g) for g in grup))
