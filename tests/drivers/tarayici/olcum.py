"""Derlemeyi ölçümün dışında tut. Her örnek ayrı süreç, Linux tepe RSS."""
from pathlib import Path
from statistics import median
from subprocess import run
from tempfile import TemporaryDirectory
from time import perf_counter_ns

KAYNAK = 'tests/drivers/uygulama/t1_olcum_test.kem'
CSS = 'article p.orta{margin:1px;padding:2px;background-color:white;color:green}'*63+'p.x{color:blue}'
BEKLE = [62720, len(CSS.encode()), 3+896*2, 64, (3+896)*64]


def olc(dizin, der):
    ir, ikili, rapor = dizin/(der+'.ll'), dizin/der, dizin/'rss'
    with ir.open('wb') as f:
        run(['build/'+der, '--llvm', KAYNAK], stdout=f, check=True)
    run(['clang', '-x', 'ir', ir, '-x', 'none', 'build/kdl_runtime.o',
         'build/kdl_runtime_mmio.o', '-o', ikili], check=True)
    for n, kip in enumerate(('girdi', 'html', 'css', 'stil'), 2):
        zaman, bellek = [], []
        for _ in range(5):
            bas = perf_counter_ns()
            r = run(['/usr/bin/time', '-f', '%M', '-o', rapor, ikili, kip],
                    check=True, timeout=30, capture_output=True)
            zaman.append((perf_counter_ns()-bas)/1e6)
            assert list(map(int, r.stdout.split())) == BEKLE[:n], r.stdout
            bellek.append(int(rapor.read_text()))
        print(f'{der} {kip} {median(zaman):.2f} ms {max(bellek)} KiB')


if __name__ == '__main__':
    print('HTML ve CSS baytı, düğüm, kural, karşılaştırma', *BEKLE)
    with TemporaryDirectory(dir='build') as d:
        for derleyici in ('kemgu', 'codegen'):
            olc(Path(d), derleyici)
