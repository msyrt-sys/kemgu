"""TCP aktarım kapısı: üretim gövdesi modeli, kayıplı tel, bayt başına komut tavanı."""
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

sys.path[:0] = ['tests/aktarim213', 'tests/cekirdek207']
from imaj197 import bagla

# 512 KiB iki yön, 8 kısa bağ. al ve yaz bayt başına, tur ve kisa ileti başına
# komut. Tavan 30 Aralık ölçümünün yaklaşık bir çeyrek üstü. Eski alım 53,6 idi.
TAVAN = {'virtio-net-pci': dict(tur=12600, al=6.2, yaz=10.2, kisa=80000),
         'e1000': dict(tur=14200, al=6.2, yaz=10.4, kisa=80000)}


def olc(pc, model):
    import olc213
    with TemporaryDirectory(dir='build', prefix='a213-') as td:
        v = olc213.kos(Path(td).resolve(), pc, model, 32, 8)
    for ad, tavan in TAVAN[model].items():
        print(f'AKTARIM213 {model} {ad} {v[ad]:.2f} (tavan {tavan})')
    assert all(v[ad] <= t for ad, t in TAVAN[model].items()), v


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    if len(sys.argv) == 3:
        olc(Path(sys.argv[1]), sys.argv[2])
        raise SystemExit
    os.environ['KEMGU_HIZLANDIRICI'] = 'tcg'
    with TemporaryDirectory(dir='build', prefix='p213-') as td:
        pc = Path(td).resolve()/'pc'
        bagla(pc)
        isler = [('model.py',), ('kayip.py', pc), *(('kapi.py', pc, m) for m in TAVAN)]
        def kos(a):
            subprocess.run([sys.executable, '-B', Path(__file__).with_name(a[0]), *map(str, a[1:])],
                           check=True, timeout=120)
        # Model erken biterse kayıp deneyi ile iki aygıt aynı anda QEMU açabilir.
        with ThreadPoolExecutor(2) as h:
            list(h.map(kos, isler))
    print('AKTARIM213 OK')
