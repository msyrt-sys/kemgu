"""Gerçek ayrıştırıcıda parça eşliği ve sektör sınırı bozmaları."""
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory

D = Path(__file__).parent
KOK = Path.cwd()


def derle(w, kaynak, ad):
    ir = w/(ad+'.ll')
    with ir.open('wb') as f:
        subprocess.run([KOK/'build/kemgu', '--llvm', '--tahliye', kaynak],
                       cwd=w, stdout=f, check=True)
    program = w/ad
    subprocess.run(['clang', '-O2', '-Wno-override-module', '-x', 'ir', ir, '-x',
                    'none', 'build/kdl_runtime.o', '-o', program], check=True)
    return program


def kos(w):
    # Ayrı kök ve ayrı ikililer. Çalışma ağacındaki kaynaklara yazılmaz.
    for ad in ('fs','ortak'):
        shutil.copytree(Path('drivers')/ad, w/'drivers'/ad)
    shutil.copy(D/'model.kem', w/'model.kem')
    program = derle(w, 'model.kem', 'saglam')
    for i in range(10):
        assert subprocess.check_output([program, str(i)], timeout=10)==b'10000\n'
    print('DIZIN212 eşlik 100000/100000')
    for dosya, eski, yeni in (
        ('dizin', 'için b: bloklar {\n        değişken ofs:',
         'için b: bloklar {\n        gecerli=yanlış; değişken ofs:'),
        ('imaj', 'değişken ofs: tam32=0;', 'bas=i; değişken ofs: tam32=0;'),
    ):
        p = w/'drivers/fs'/('fat32_'+dosya+'.kem')
        s = p.read_text(encoding='utf-8')
        assert s.count(eski)==1 and yeni not in s
        p.write_text(s.replace(eski,yeni), encoding='utf-8', newline='')
        program = derle(w, 'model.kem', dosya)
        r = subprocess.run([program, '0'], capture_output=True, timeout=10)
        assert r.returncode==6 and r.stdout.strip().isdigit(), (dosya,r)
        print('DIZIN212 RED',dosya, r.returncode,r.stdout.strip())
        p.write_text(s, encoding='utf-8', newline='')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Denetimler kapalı')
    with TemporaryDirectory(dir='build', prefix='m212-') as td:
        kos(Path(td).resolve())
