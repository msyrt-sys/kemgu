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
BUTCE = {ad: int(n) for ad, n in re.findall(r"genel sabit (\w+): tam32 = (\d+);", KOD)}
assert BUTCE["BUYUK_BAYT"] == 2**20 and BUTCE["BUYUK_DUGUM"] == 20000
maske = [0]*128
glif_ciz(maske, 8, 16, FONT, 0, 0, ord("K"), 255, 0)
adet = (EN//8)*(YUK//16)
BEKLE = [(20000, 0), ((20000-4)//2, 0), (adet, adet*maske.count(255))]


def olc(w, der):
    ir, ikili, rapor = w/(der+'.ll'), w/der, w/'rss'
    with ir.open('wb') as f:
        run(['build/'+der, '--llvm', KOK/'olcum_t4.kem.in'], stdout=f, check=True)
    run(['clang', '-x', 'ir', ir, '-x', 'c', KOK/'olcum_t2.c', f'-DPIKSEL={EN*YUK}',
         '-x', 'none', 'build/kdl_runtime.o', 'build/kdl_runtime_mmio.o', '-o', ikili], check=True)
    for i, ad in enumerate(('ayrıştırma', 'yerleşim', 'çizim')):
        sure, rss = [], []
        for _ in range(3):
            r = run(['/usr/bin/time', '-f', '%M', '-o', rapor, ikili, str(i)],
                    capture_output=True, timeout=30, check=True)
            n, mavi, ns = map(int, r.stdout.split())
            assert (n, mavi) == BEKLE[i], (ad, n, mavi, BEKLE[i])
            sure.append(ns/1e6)
            rss.append(int(rapor.read_text(encoding='utf-8')))
        print(f'{der} {ad} {median(sure):.2f} ms {max(rss)} KiB', flush=True)


        assert median(sure) <= BUTCE["BUYUK_MS"], (ad, sure)
        assert max(rss) <= BUTCE["BUYUK_KIB"], (ad, rss)


if __name__ == '__main__':
    print('Beklenen sayılar', BEKLE)
    with TemporaryDirectory(dir='build') as dizin:
        for derleyici in ('kemgu', 'codegen'):
            olc(Path(dizin), derleyici)
