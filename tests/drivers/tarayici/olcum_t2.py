"""Büyük belgede birikimli aşama süreleri ve süreç başına tepe RSS."""
from pathlib import Path
import re
from statistics import median
from subprocess import run
from tempfile import TemporaryDirectory
import sys

sys.path.insert(0, 'tests/qemu')
from psf_kahin import font_yukle, glif_ciz

KOK = Path('tests/drivers/tarayici')
KOD = Path('test/kullanici/tarayici/butce.kem').read_text(encoding='utf-8')
EN, YUK = (int(re.search(rf'TUVAL_{ad}: tam32 = (\d+);', KOD)[1]) for ad in ('EN', 'BOY'))
FONT = font_yukle()
METIN = ' '.join(['KEMGU']*6)
HARF = len(METIN.replace(' ', ''))
SATIR = len(f'<p class=x>{METIN}</p>'.encode())
RESIM = [0]*(EN*YUK)
for y in range(2, YUK, 20):
    for x, ch in enumerate(METIN):
        glif_ciz(RESIM, EN, YUK, FONT, 2+8*x, y, ord(ch), 255, 0xffffff)
BEKLE = [(1000*SATIR, 0), (1000*HARF, 0), (len(range(2, YUK, 20))*HARF, RESIM.count(255))]


def olc(w, der):
    ir, ikili, rapor = w/(der+'.ll'), w/der, w/'rss'
    with ir.open('wb') as f:
        run(['build/'+der, '--llvm', KOK/'olcum_t2.kem.in'], stdout=f, check=True)
    run(['clang', '-x', 'ir', ir, '-x', 'c', KOK/'olcum_t2.c', f'-DPIKSEL={EN*YUK}',
         '-x', 'none', 'build/kdl_runtime.o', 'build/kdl_runtime_mmio.o', '-o', ikili], check=True)
    for i, ad in enumerate(('stil', 'yerleşim', 'çizim')):
        sure, rss = [], []
        for _ in range(5):
            r = run(['/usr/bin/time', '-f', '%M', '-o', rapor, ikili, str(i)],
                    capture_output=True, timeout=30, check=True)
            n, mavi, ns = map(int, r.stdout.split())
            assert (n, mavi) == BEKLE[i], (ad, n, mavi, BEKLE[i])
            sure.append(ns/1e6)
            rss.append(int(rapor.read_text(encoding='utf-8')))
        print(f'{der} {ad} {median(sure):.2f} ms {max(rss)} KiB', flush=True)


if __name__ == '__main__':
    print('Beklenen sayılar', BEKLE)
    with TemporaryDirectory(dir='build') as dizin:
        for derleyici in ('kemgu', 'codegen'):
            olc(Path(dizin), derleyici)
