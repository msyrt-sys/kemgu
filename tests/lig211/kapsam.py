"""Kısa kapı dışında kabul kümesini, tanıları ve çıplak hedefleri karşılaştır."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess as sp
import sys

from lig import KOK, sinirla


def tara(taban, yeni):
    yollar = sp.check_output(['git', 'ls-files', '-z', '*.kem']).decode().split('\0')[:-1]
    yollar += [str(p.relative_to(Path.cwd())) for p in sorted(KOK.rglob('*.kem.in'))]
    if len(yollar) < 5000:
        raise ValueError('Korpus bulunamadı')

    def dene(yol):
        a, b = [sp.run([i, *kip, yol], capture_output=True, timeout=90) for i in (taban, yeni)]
        if a.returncode != b.returncode or b.returncode not in (0, 1) or a.stderr != b.stderr:
            raise ValueError((kip, yol, a.returncode, b.returncode, b.stderr[:160]))
        if a.stdout != b.stdout:
            if kip != ['--llvm'] or b.returncode:
                raise ValueError((kip, yol))
            sp.run(['opt', '-passes=verify', '-disable-output', '-'], input=b.stdout,
                   timeout=60, check=True)
            print('Konak IR değişti', yol, flush=True)
            return 'doğrulandı'
        return 'ret' if b.returncode else 'aynı'

    with ThreadPoolExecutor(2) as havuz:
        for kip in (['--check'], ['--llvm', '--mimari', 'arm64'],
                    ['--llvm', '--mimari', 'x86_64-none'], ['--llvm']):
            print(kip, len(yollar), dict(Counter(havuz.map(dene, yollar))), flush=True)


if __name__ == '__main__':
    sinirla()
    tara(*sys.argv[1:])
