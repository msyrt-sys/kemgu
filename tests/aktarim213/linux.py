"""Dalga 210 newc yöntemi. Önceden sağlanmış yerel Linux, disk yok."""
from pathlib import Path
import struct
import subprocess

from bekle import bekle
from qemu_arm import qemu_ac


def konuk(w, kernel, adet, kisa, ag):
    assert kernel.resolve().is_relative_to(Path('build').resolve())
    imaj = bytearray()

    def ekle(ad, kip, veri=b'', aygit=(0, 0)):
        yol = ad.encode()+b'\0'
        alan = (len(imaj)+1, kip, 0, 0, 1, 0, len(veri), 0, 0, *aygit, len(yol), 0)
        imaj.extend(b'070701'+b''.join(b'%08x' % v for v in alan)+yol)
        imaj.extend(bytes(-len(imaj) % 4))
        imaj.extend(veri)
        imaj.extend(bytes(-len(imaj) % 4))

    ekle('dev', 0o40755)
    ekle('proc', 0o40755)
    ekle('dev/console', 0o20600, aygit=(5, 1))
    subprocess.run(['clang', '-target', 'x86_64-linux-gnu', '-fuse-ld=lld', '-nostdlib',
                    '-static', '-ffreestanding', '-O2', '-Wall', '-Werror', '-Wl,-Ttext=0x54200000',
                    f'-DADET={adet}', f'-DKISA={kisa}', Path(__file__).with_suffix('.c'),
                    '-o', w/'init'], check=True)
    ekle('init', 0o100755, (w/'init').read_bytes())
    ekle('TRAILER!!!', 0)
    imaj.extend(bytes(-len(imaj) % 512))
    (w/'kok').write_bytes(imaj)
    # Linux yüksek yarıda, kullanıcı düşük yarıda. Dalga 207 eklentisi.
    so = w/'say.so'
    subprocess.run(['cc', '-shared', '-O2', '-Wall', '-Werror', '-fPIC',
                    'tests/cekirdek207/say207.c', '-o', so], check=True)
    yol = w/'say.bin'
    yol.write_bytes(struct.pack('=13Q', 0, 2, 4, 0, 1 << 63, *([0]*8)))
    log = w/'seri'
    iz = w/'iz'
    argv = ['qemu-system-x86_64', '-machine', 'q35', '-accel', 'tcg', '-cpu', 'qemu64',
            '-m', '256M', '-smp', '1', '-display', 'none', '-no-reboot', *ag,
            '-kernel', str(kernel), '-initrd', str(w/'kok'), '-monitor', 'none', '-serial', 'stdio',
            '-plugin', f'{so},yol={yol}', '-trace', f'enable=virtio_queue_notify,file={iz}',
            '-append', 'console=ttyS0 quiet rdinit=/init net.ifnames=0']
    with log.open('wb') as f, qemu_ac(argv, stdout=f, stdin=subprocess.DEVNULL) as p:
        b = bekle('Linux', log.read_bytes, lambda s: any(x in s for x in
                  (b'OK213', b'HATA ', b'Kernel panic')), sure=180, surec=p)
        assert b'OK213' in b, b[-800:]
        print([l for l in b.splitlines() if b'virtio' in l or b'OK213' in l])
    print('RXZ TXZ', [iz.read_bytes().count(b' n %d vq ' % i) for i in (0, 1)])
    n, _, _, _, _, *v = struct.unpack('=13Q', yol.read_bytes())
    assert n == 8
    return {ad: (v[2*i+1], v[2*i], '') for i, ad in enumerate(['tur', 'al', 'yaz', 'kisa'])}
