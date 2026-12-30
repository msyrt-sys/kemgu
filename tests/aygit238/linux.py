"""Yerel x86_64 bzImage ve açılmış Ubuntu initrd. Ağ veya konak aygıtı kullanmaz."""
import json
from pathlib import Path
import subprocess as sp
import sys
from tempfile import TemporaryDirectory

from olc import AYGIT, BOY, D, calistir, komut, imajlar, sayac, sifirla, oku_sayac

MODUL = {'nvme': ['nvme-auth', 'nvme-core', 'nvme'], 'ahci': ['libahci', 'ahci'],
         'usb': ['xhci-pci-renesas', 'xhci-pci', 'usb-storage'], 'virtio': []}


def initrd(w, kok, ad):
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
    for i, modul in enumerate(MODUL[ad]):
        dosya, = kok.rglob(modul+'.ko.zst')
        ekle(f'm{i}', 0o100644, sp.check_output(['zstd', '-dc', dosya]))
    disk = {'nvme': 'nvme0n1', 'virtio': 'vda'}.get(ad, 'sda')
    sp.run(['clang', '-target', 'x86_64-linux-gnu', '-fuse-ld=lld', '-nostdlib', '-static',
            '-ffreestanding', '-O2', '-Wall', '-Werror', '-Wl,-Ttext=0x54200000',
            f'-DMODUL={len(MODUL[ad])}', f'-DDISK="/dev/{disk}"', D/'linux.c', '-o', w/'init'], check=True)
    ekle('init', 0o100755, (w/'init').read_bytes())
    ekle('TRAILER!!!', 0)
    (w/'kok').write_bytes(b+bytes(-len(b) % 512))


def linux(kernel, kok, ad):
    assert all(p.resolve().is_relative_to(Path('build').resolve()) for p in (kernel, kok))
    with TemporaryDirectory(dir='build', prefix='l238-') as td:
        w = Path(td)
        initrd(w, kok, ad)
        tablo = {0: 'kullanici', 1 << 63: 'cekirdek'}
        sayac(w, tablo, None)
        once, sonra = imajlar()
        argv = komut(w, ad)+['-kernel', kernel, '-initrd', w/'kok', '-append',
                              'console=ttyS0 quiet rdinit=/init random.trust_cpu=on']
        for _ in range(3):
            sifirla(w, tablo)
            calistir(w, argv, once, b'OK238', True)
            assert (w/'disk.img').read_bytes() == sonra
            sonuc = []
            for i, s in enumerate(oku_sayac(w, tablo)):
                assert s['cekirdek'] and s['kullanici']
                sonuc.append(dict(ad=ad, boy=BOY[i//2], yon='OY'[i%2], ham=sum(s.values()), simge=s))
            print(json.dumps(sonuc), flush=True)


if __name__ == '__main__':
    for ad in sys.argv[3:] or AYGIT:
        linux(Path(sys.argv[1]), Path(sys.argv[2]), ad)
