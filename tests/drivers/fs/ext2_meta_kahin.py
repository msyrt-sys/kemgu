"""mke2fs imajını C ve self-host ext2 okuyucularına karşı ölçer."""
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory


def kos(*args, **kwargs):
    return subprocess.run(args, check=True, capture_output=True, **kwargs)


def derle(w, kaynak):
    for ad in ('kemgu', 'codegen'):
        derleyici = Path('build') / (ad + ('.exe' if os.name == 'nt' else ''))
        kontrol = kos(derleyici, '--check', kaynak)
        if ad == 'codegen' and not kontrol.stdout.startswith(b'OK'):
            raise AssertionError(kontrol.stdout)
        ir = w / (ad + '.ll')
        ir.write_bytes(kos(derleyici, '--llvm', kaynak).stdout)
        exe = w / (ad + '.exe')
        kos('clang', '-x', 'ir', ir, '-x', 'none', 'build/kdl_runtime.o',
            'build/kdl_runtime_mmio.o', '-o', exe)
        yield exe


def imaj_yap(w, *, boy=1024, secenek='filetype', mib=12, dosyalar=None, baglantilar=None):
    kok = w / 'kok'
    kok.mkdir()
    for ad, b in (dosyalar or {'çizgi.txt': b'ust\n', 'alt/z.txt': b'alt'}).items():
        hedef = kok / ad
        hedef.parent.mkdir(parents=True, exist_ok=True)
        hedef.write_bytes(b)
    for ad, hedef in (baglantilar or {}).items():
        bag = kok / ad
        bag.parent.mkdir(parents=True, exist_ok=True)
        bag.symlink_to(hedef)
    imaj = w / 'ext2.img'
    with imaj.open('wb') as f:
        f.truncate(mib * 1024**2)
    kos('mke2fs', '-q', '-F', '-t', 'ext2', '-b', str(boy), '-O', secenek,
        '-d', kok, imaj)
    return imaj


def debugfs(imaj, komut):
    return kos('debugfs', '-R', komut, imaj).stdout.decode('utf-8')


def ornek(w, exe, boy, secenek):
    imaj = imaj_yap(w, boy=boy, secenek=secenek)
    beklenen = []
    for kayit in debugfs(imaj, 'ls -p /').splitlines():
        if kayit.startswith('/'):
            _, no, _, _, _, ad, boyut, _ = kayit.split('/')
            if not boyut:
                bilgi = debugfs(imaj, f'stat <{no}>')
                boyut = bilgi.split('Size:', 1)[1].split()[0]
            beklenen.append(f'{no} {boyut} {ad}')
    assert {x.split(' ', 2)[2] for x in beklenen} >= {'.', '..', 'çizgi.txt', 'alt'}
    for ikili in exe:
        sonuc = kos(ikili, imaj, timeout=60).stdout.decode('utf-8').splitlines()
        assert sonuc == beklenen, (sonuc, beklenen)
    with imaj.open('r+b') as f:
        f.seek(1024 + 56)
        f.write(b'\x00\x00')
    for ikili in exe:
        sonuc = subprocess.run([ikili, imaj], capture_output=True, timeout=60)
        assert (sonuc.returncode, sonuc.stdout.strip()) == (1, b'ext2 super blok imzasi'), sonuc


def main():
    if not all(shutil.which(x) for x in ('mke2fs', 'debugfs')):
        print('ATLANDI: ext2 kâhini için mke2fs ve debugfs gerekiyor')
        return
    with TemporaryDirectory(prefix='ext2-meta-', dir='build') as tmp:
        w = Path(tmp)
        exe = list(derle(w, 'tests/drivers/fs/ext2_meta_test.kem'))
        for boy, secenek in ((1024, 'filetype'), (4096, '^filetype')):
            vaka = w / str(boy)
            vaka.mkdir()
            ornek(vaka, exe, boy, secenek)
            print(f'ext2 metadata {boy}: debugfs, C, self-host ve bozuk imza doğrulandı')


if __name__ == '__main__':
    try:
        main()
    except subprocess.CalledProcessError as e:
        raise SystemExit(f'{e}: {e.stdout!r} {e.stderr!r}') from e
