"""İzlenen dosyalara yazmadan her bozmayı taze konuk ve imajda dene."""
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

D = Path(__file__).parent
BOZMALAR = [
    ('senaryo', 'yanit(TAM), son=TAM)', 'yanit(TAM[::-1]), son=TAM)', 'AssertionError: duz.txt'),
    ('senaryo', "f'identity\\r\\nRange: bytes={ofset}-'", "f'identity\\r\\nRange: bytes={ofset+1}-'", 'AssertionError: (\'/kalan\''),
]


def boz(ad, eski, yeni, iz):
    with TemporaryDirectory(dir='build', prefix='boz271-') as td:
        for p in D.glob('*.py'):
            s = p.read_text(encoding='utf-8')
            if p.stem == ad:
                assert s.count(eski) == 1, eski
                s = s.replace(eski, yeni)
            (Path(td)/p.name).write_text(s, encoding='utf-8', newline='')
        r = subprocess.run([sys.executable, '-B', str(Path(td)/'kos.py'), '--tek', 'arm64'],
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=60)
        son = r.stdout.decode().splitlines()[-1]
        assert r.returncode == 1 and son.startswith(iz), (eski, r.returncode, son)
        print('RED', eski, son[:100], flush=True)


if __name__ == '__main__':
    for b in BOZMALAR:
        boz(*b)
