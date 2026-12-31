"""Yerel Linux Image veya bzImage ve bellekte initramfs. Disk ve ağ yok."""
import argparse
import os
from pathlib import Path
import re
from statistics import median
import subprocess
from tempfile import TemporaryDirectory

from olc210 import D, blok_eklenti, blok_sonuc
from bekle import bekle, qmp_baglan
from dalga12_kahin import Qmp
from qemu_arm import komut, qemu_ac


def derle(w, arm, kvm):
    # Dalga 200 newc düzeni. Aygıt düğümü yalnız konukta.
    imaj = bytearray()

    def ekle(ad, kip, veri=b'', aygit=(0, 0)):
        yol = ad.encode()+b'\0'
        alan = (len(imaj)+1, kip, 0, 0, 1, 0, len(veri), 0, 0, *aygit, len(yol), 0)
        imaj.extend(b'070701'+b''.join(b'%08x' % v for v in alan)+yol)
        imaj.extend(bytes(-len(imaj) % 4))
        imaj.extend(veri)
        imaj.extend(bytes(-len(imaj) % 4))

    ekle('dev', 0o40755)
    ekle('dev/console', 0o20600, aygit=(5, 1))
    hedef = ('aarch64' if arm else 'x86_64')+'-linux-gnu'
    for ad in ['init', 'bos']:
        ek = ['-DBOS'] if ad == 'bos' else ['-Wl,-Ttext=0x54200000']
        subprocess.run(['clang', '-target', hedef, '-fuse-ld=lld', '-nostdlib', '-static',
                        '-ffreestanding', '-O2', '-Wall', '-Werror', *ek,
                        *(['-DKVM'] if kvm else []), D/'linux.c', '-o', w/ad], check=True)
        ekle(ad, 0o100755, (w/ad).read_bytes())
    ekle('TRAILER!!!', 0)
    imaj.extend(bytes(-len(imaj) % 512))
    (w/'kok').write_bytes(imaj)


def tur(w, kernel, arm, kvm, cpu):
    derle(w, arm, kvm)
    tty = 'ttyAMA0' if arm else 'ttyS0'
    ek = ['-m', '256M', '-smp', '1', '-display', 'none', '-nic', 'none', '-no-reboot',
          '-kernel', str(kernel), '-initrd', str(w/'kok'), '-monitor', 'none', '-serial', 'stdio',
          '-qmp', f'unix:{w}/qmp,server=on,wait=off', '-S',
          '-append', f'console={tty} quiet rdinit=/init']
    if arm:
        assert kvm
        argv = komut(ek, hiz='kvm')
    else:
        argv = ['qemu-system-x86_64', '-machine', 'q35', '-accel', 'kvm' if kvm else 'tcg',
                '-cpu', 'host' if kvm else 'qemu64', *ek]
    if not kvm:
        argv.extend(blok_eklenti(w))
    log = w/'seri'
    with log.open('wb') as f, qemu_ac(argv, stdout=f, stdin=subprocess.DEVNULL) as p:
        with qmp_baglan(w/'qmp', p) as sock, sock.makefile('wb', buffering=0) as fw, sock.makefile('rb') as fr:
            q = Qmp(fw, fr)
            tek, = q.call('query-cpus-fast')
            assert q.call('query-kvm')['enabled'] == kvm
            if kvm:
                os.sched_setaffinity(tek['thread-id'], {cpu})
            q.call('cont')
            b = bekle('Linux init', log.read_bytes, lambda s: any(x in s for x in
                      (b' OK', b'HATA210', b'Kernel panic')), sure=65, surec=p)
            m = re.search(rb'LINUX210 (\d+) (\d+) OK', b)
            assert m and int(m[1]) and int(m[2]), b[-600:]
            if kvm:
                return int(m[1])*1e9/int(m[2])/8
            return blok_sonuc(w)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    p = argparse.ArgumentParser()
    p.add_argument('kernel', type=Path)
    p.add_argument('--arm', action='store_true')
    p.add_argument('--kvm', action='store_true')
    p.add_argument('--cpu', type=int, default=12)
    p.add_argument('--tur', type=int, default=3)
    a = vars(p.parse_args())
    assert a['kernel'].resolve().is_relative_to(Path('build').resolve())
    v = []
    for _ in range(a.pop('tur')):
        with TemporaryDirectory(dir='build', prefix='l210-') as td:
            v.append(tur(Path(td).resolve(), **a))
    print('ns' if a['kvm'] else 'komut', v, 'ortanca', median(v))
