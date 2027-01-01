"""Önceki 15 iş. İki hedefte nesnenin tamamını karşılaştır, konakta çalıştır."""
from hashlib import sha256
from pathlib import Path
import subprocess as sp
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'lig211'))
from lig import KOK, RUNTIME, SONUC, dogrula, kos


def dene(d, eski, yeni):
    print('iş', 'hedef', 'bayt', 'taban_sha256', 'son_sha256', 'koşum', sep='\t')
    for ad, boylar in SONUC.items():
        f = KOK / (ad + '.kem.in')
        for hedef, bayrak in [('aarch64', '-mcpu=native'), ('x86_64', '-march=x86-64')]:
            nesneler = []
            for ikili in (eski, yeni):
                ir = kos(ikili, '--llvm', f)
                # Ortak barındırılan IR. --mimari x86_64 Windows içindir,
                # yabancı hedefte konak kurallarını devre dışı bırakır.
                komut = ['clang', '-target', hedef+'-unknown-linux-gnu', bayrak,
                         '-O3', '-ffp-contract=off', '-Wno-override-module', '-x', 'ir',
                         '-c', '-', '-o', '-']
                nesneler.append(sp.run(komut, input=ir.encode(), check=True,
                                        stdout=sp.PIPE, timeout=60).stdout)
            if not nesneler[0].startswith(b'\x7fELF') or nesneler[0] != nesneler[1]:
                raise ValueError((ad, hedef, 'nesne farklı'))
            adet = 0
            if hedef == 'aarch64':
                (d / 'k.o').write_bytes(nesneler[1])
                kos('clang', d / 'k.o', RUNTIME, '-lm', '-o', d / 'k')
                for n in boylar:
                    dogrula(ad, n, kos(d / 'k', str(n)))
                    adet += 1
            print(ad, hedef, len(nesneler[0]), *(sha256(b).hexdigest() for b in nesneler),
                  adet, sep='\t', flush=True)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory(dir='build', prefix='eski265-') as td:
        dene(Path(td), *sys.argv[1:])
