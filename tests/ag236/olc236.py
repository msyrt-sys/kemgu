"""VirtIO uçtan uca ölçüm. Linux paydası 213'ün aynı iş yükü veya yerel imaj."""
import argparse
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import re
from statistics import median
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, 'tests/ag230')
from aktar230 import olc213, toplu

# docs/drivers/codex213_bulgular.md, VirtIO, yön başına komut.
LINUX = dict(al=4.10, yaz=9.26, tur=18320, kisa=92559)


def aktar(pc, kisa=False, linux=None):
    adet, n = (32, 8) if kisa else (1024, 1000)
    cikti = StringIO()
    try:
        with TemporaryDirectory(dir='build', prefix='a236-') as td, redirect_stdout(cikti):
            v = olc213.kos(Path(td).resolve(), pc, 'virtio-net-pci', adet, n, linux)
    finally:
        print(cikti.getvalue(), end='')
    assert v.keys() == LINUX.keys() and min(v.values()) > 0
    if not linux:
        say, = re.findall(r'^IRQ RXZ TXZ RX TX düşen \[\d+, ([0-9, ]+)\]', cikti.getvalue(), re.M)
        assert toplu(*map(int, say.split(','))), say
    return v


def olc(a):
    payda = aktar(None, linux=a.linux) if a.linux else LINUX
    print('Linux', a.linux or 'Dalga 213 (kayıtlı)', payda)
    sonuclar = {pc: [] for pc in a.pc}
    for i in range(a.tur):
        for pc in (a.pc if i % 2 == 0 else a.pc[::-1]):
            print('Tur', i+1, pc, flush=True)
            sonuclar[pc].append(aktar(pc))
    for pc, olcum in sonuclar.items():
        for ad in LINUX:
            orta = median(t[ad] for t in olcum)
            print(pc, ad, round(orta, 4), 'Linux oranı', round(orta/payda[ad], 4))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler kapalı')
    p = argparse.ArgumentParser()
    p.add_argument('pc', type=Path, nargs='+')
    p.add_argument('--tur', type=int, default=3)
    p.add_argument('--linux', type=Path)
    olc(p.parse_args())
