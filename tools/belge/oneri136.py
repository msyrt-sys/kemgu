"""Yamaları izlenmeyen, benzersiz bir dizinde uygula ve derleyiciyi doğrula."""
import argparse
import filecmp
from pathlib import Path
import resource
import shutil
import subprocess
import tempfile

from envanter136 import DIZIN, KAYNAK
from olc136 import bellek, olc


def kos(*args, **kw):
    bellek()
    subprocess.run(args, check=True, timeout=1800, **kw)


def uygula(grup):
    kok = Path('build/oneri')
    kok.mkdir(parents=True, exist_ok=True)
    d = Path(tempfile.mkdtemp(prefix=grup + '-', dir=kok)).resolve().relative_to(Path.cwd())
    print(d, flush=True)
    (d / KAYNAK.parent).mkdir()
    for ad in [KAYNAK, Path('selfhost/konak.kem')]:
        shutil.copyfile(ad, d / ad)
    for g in ('ptgk' if grup == 'hepsi' else grup):
        yama = DIZIN / (g + '.patch')
        # Her parçanın tam bağlamı önce temiz kaynakta doğrulanır.
        kos('git', 'apply', '--check', yama)
        kos('git', 'apply', '-C0', '--directory=' + str(d), yama)
    return d


def derle(d, hizli):
    f = d / KAYNAK
    ikili = d / 'cg'
    kos('build/codegen', '--check', f)
    with (d / 'a.ll').open('wb') as out:
        kos('build/codegen', '--llvm', '--tahliye', f, stdout=out)
    if hizli:
        kos('clang', '-O0', '-x', 'ir', d / 'a.ll', 'build/kdl_runtime_lto.ll', '-o', ikili)
    else:
        kos('clang', '-O2', '-flto', '-x', 'ir', d / 'a.ll', '-x', 'none',
            'build/kdl_runtime_lto.o', '-o', ikili)

    def yigin():
        resource.setrlimit(resource.RLIMIT_STACK, (900 * 1024, resource.getrlimit(resource.RLIMIT_STACK)[1]))

    with (d / 'b.ll').open('wb') as out:
        kos(ikili, '--llvm', '--tahliye', f, stdout=out, preexec_fn=yigin)
    if not filecmp.cmp(d / 'a.ll', d / 'b.ll', shallow=False) or (d / 'a.ll').read_bytes().count(b'\ndefine ') < 500:
        raise ValueError('Sabit nokta doğrulanmadı')
    olc('build/codegen', d / 'taban.json')
    olc(ikili, d / 'son.json', d / 'taban.json')
    if not hizli:
        kos('python3', '-B', 'tools/belge/tani136.py', f, '--derleyici', ikili, '--olcum', d / 'son.json')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('grup', choices=['p', 't', 'g', 'k', 'hepsi'])
    p.add_argument('--yalniz-uygula', action='store_true')
    a = p.parse_args()
    dizin = uygula(a.grup)
    if not a.yalniz_uygula:
        derle(dizin, a.grup != 'hepsi')
