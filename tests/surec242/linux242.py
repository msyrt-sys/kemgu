"""Yerel çekirdeği tek vCPU ile bellekte başlat. Disk ve ağ yok."""
from pathlib import Path
import subprocess

from olc242 import D, oku, sayac
from bekle import bekle
from qemu_arm import komut, qemu_ac


def derle(w, arm):
    b = bytearray()

    def ekle(ad, kip, veri=b'', aygit=(0, 0)):
        yol = ad.encode()+b'\0'
        alan = (len(b)+1, kip, 0, 0, 1, 0, len(veri), 0, 0, *aygit, len(yol), 0)
        b.extend(b'070701'+b''.join(b'%08x' % v for v in alan)+yol)
        b.extend(bytes(-len(b) % 4))
        b.extend(veri)
        b.extend(bytes(-len(b) % 4))

    ekle('dev', 0o40755)
    ekle('dev/console', 0o20600, aygit=(5, 1))
    hedef = ('aarch64' if arm else 'x86_64')+'-linux-gnu'
    eski = oku(D.parent/'surec210/linux.c')
    ortak = eski[:eski.index('#ifdef BOS')]
    klon = eski[eski.index('// CLONE_VM'):eski.index('void cocuk(')]
    saat = eski[eski.index('static unsigned long saat'):eski.index('static int tur')]
    (w/'yuk').write_bytes(b''.join(bytes([i+1])*4095+bytes([255-i]) for i in range(240)))
    for ad in ('init', 'bos', 'mb'):
        kod = eski if ad == 'bos' else ortak+('#ifndef BUYUK\n'+klon+saat+'#endif\n')+oku(D/'linux.c')
        ek = {'init': ['-Wl,-Ttext=0x54200000'], 'bos': ['-DBOS'], 'mb': ['-DBUYUK']}[ad]
        subprocess.run(['clang', '-target', hedef, '-fuse-ld=lld', '-nostdlib', '-static',
                        '-ffreestanding', '-O2', '-Wall', '-Werror', '-Wl,-z,max-page-size=4096',
                        *ek, '-x', 'c', '-', '-o', ad], cwd=w, input=kod.encode(), check=True)
        veri = (w/ad).read_bytes()
        if ad == 'mb':
            assert len(veri) <= 2**20
            veri = veri.ljust(2**20, b'\0')
        ekle(ad, 0o100755, veri)
    ekle('TRAILER!!!', 0)
    (w/'kok').write_bytes(b+bytes(-len(b) % 512))


def linux(w, arm, kernel):
    assert kernel.resolve().is_relative_to(Path('build').resolve())
    derle(w, arm)
    ek, sonuc = sayac(w)
    tty = 'ttyAMA0' if arm else 'ttyS0'
    argv = ['-m', '512M', '-smp', '1', '-display', 'none', '-nic', 'none', '-no-reboot',
            '-kernel', kernel, '-initrd', w/'kok', '-monitor', 'none', '-serial', 'stdio',
            '-append', f'console={tty} quiet rdinit=/init random.trust_cpu=on', *ek]
    argv = komut(argv, hiz='tcg') if arm else ['qemu-system-x86_64', '-machine', 'q35',
                                              '-accel', 'tcg', '-cpu', 'qemu64', *argv]
    log = w/'seri'
    with log.open('wb') as f, qemu_ac(argv, stdout=f, stdin=subprocess.DEVNULL) as p:
        b = bekle('Linux init', log.read_bytes, lambda s: any(x in s for x in
                  (b'OK242', b'HATA242', b'Kernel panic')), sure=65, surec=p)
        assert b'OK242' in b, b[-900:]
    return sonuc()
