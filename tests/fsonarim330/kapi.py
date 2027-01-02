"""Dosya sistemi ve disk onarımlarının kalıcı sınaması (D-1855 ve sonrası).

Her sınama gerçek sürücüyü konakta koşar, sonucu bağımsız bir okuyucu ve fsck ile denetler.
--boz: onarımın özünü geçici kopyada bozar, yalnız beklenen sınamanın kırmızı olduğunu ister."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import shutil
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory

D = Path(__file__).resolve().parent
KOK = D.parents[1]
DERLEYICI = Path(os.environ.get('FSONARIM_DERLEYICI', KOK/'build/codegen')).resolve()


def parca(yol, bas, son):
    s = (KOK/yol).read_text(encoding='utf-8')
    i = s.index(bas)
    return s[i:s.index(son, i)]


def agac(w, boz=None):
    """Kaynakların ayrı kopyası. Bozma yalnız bu kopyaya uygulanır ve sayılır."""
    for ad in ('drivers', 'stdlib'):
        shutil.copytree(KOK/ad, w/ad, ignore=shutil.ignore_patterns('usb', '__pycache__'))
    os.symlink(KOK/'drivers/usb', w/'drivers/usb')
    (w/'tests/drivers').mkdir(parents=True)
    os.symlink(KOK/'tests/drivers/ahci', w/'tests/drivers/ahci')
    os.symlink(KOK/'tests/drivers/ortak', w/'tests/drivers/ortak')
    for ad in ('disk.kem', 'ext.kem'):
        shutil.copy(D/(ad+'.in'), w/ad)
    (w/'fat.kem').write_text((D/'fat.kem.in').read_text(encoding='utf-8')
        + parca('test/ornekler/kem_os_vfs_ortak.kem', 'işlev kv_parcalar(', 'işlev kv_aralik('), encoding='utf-8')
    if boz:
        yol, eski, yeni = boz
        p = w/yol
        s = p.read_text(encoding='utf-8')
        assert s.count(eski) == 1, ('bozma yeri', yol, s.count(eski), eski)
        p.write_text(s.replace(eski, yeni), encoding='utf-8', newline='')


def derle(w, ad):
    ikili = w/(ad+'.ikili')
    if ikili.exists():
        return ikili
    ir = w/(ad+'.ll')
    with ir.open('wb') as f:
        r = subprocess.run([DERLEYICI, '--llvm', ad+'.kem'], cwd=w, stdout=f, stderr=subprocess.PIPE)
    assert r.returncode == 0, ('derleme', ad, r.stderr[-800:].decode('utf-8', 'replace'))
    subprocess.run(['clang', '-w', '-O1', '-x', 'ir', ir, '-x', 'none', KOK/'build/kdl_runtime.o',
                    KOK/'build/kdl_runtime_mmio.o', '-o', ikili], check=True)
    return ikili


def kos(w, ad, *arg, sure=120):
    r = subprocess.run([derle(w, ad), *map(str, arg)], cwd=w, capture_output=True, timeout=sure)
    return r.returncode, r.stdout.decode('utf-8', 'replace')


def fsck(imaj):
    r = subprocess.run(['fsck.fat', '-n', imaj], capture_output=True, text=True)
    assert r.returncode == 0, ('fsck', r.stdout[-600:])


SINAMALAR, BOZMALAR = [], []


def sinama(f):
    SINAMALAR.append(f)
    return f


def boz(sinama_adi, yol, eski, yeni):
    BOZMALAR.append((sinama_adi, yol, eski, yeni))


import fat      # noqa: E402,F401  sınamalar kendilerini kaydeder
import disk     # noqa: E402,F401
import ext      # noqa: E402,F401


def dene(f, boz=None):
    with TemporaryDirectory(dir=KOK/'build', prefix='fs330-') as td:
        w = Path(td)
        agac(w, boz)
        f(w)


def bozmayi_dene(b):
    ad, *yama = b
    f = next(x for x in SINAMALAR if x.__name__ == ad)
    try:
        dene(f, yama)
    except AssertionError as e:
        assert e.args and 'derleme' not in str(e.args[0]) and 'bozma yeri' not in str(e.args[0]), e
        return f'RED {ad}: {yama[0]} {yama[1][:50]!r} -> {str(e)[:110]!r}'
    raise AssertionError(('sessiz bozma', b))


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('adlar', nargs='*')
    p.add_argument('--boz', action='store_true')
    a = p.parse_args()
    if not __debug__:
        raise RuntimeError('Denetimler kapalı')
    isci = min(4, len(os.sched_getaffinity(0)) if hasattr(os, 'sched_getaffinity') else 2)
    with ThreadPoolExecutor(max_workers=isci) as h:
        secim = [f for f in SINAMALAR if not a.adlar or f.__name__ in a.adlar]
        assert secim
        for f, _ in zip(secim, h.map(dene, secim)):
            print('TAMAM', f.__name__, flush=True)
        kirmizi = [b for b in BOZMALAR if a.boz and (not a.adlar or b[0] in a.adlar)]
        for satir in h.map(bozmayi_dene, kirmizi):
            print(satir, flush=True)
    print(f'FSONARIM330 OK sınama={len(secim)} bozma={len(kirmizi)}')
