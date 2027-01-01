"""Geçici, ağsız ARM64 denemesi. Grafik açılış ve kapı aynı diski kurar."""
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, 'tests/masa218')
from olc import KAYNAK, m
from qemu_arm import komut

REHBER = Path('belgeler/oturum/oku.htm')
IMAJ = Path('build/kem_os.img').resolve()
EK = ('-device', 'virtio-keyboard-device', '-no-reboot')


def kur(w):
    elf = w/'masaustu.elf'
    m.derle('build/codegen', KAYNAK, elf, arm=True)
    return m.disk_kur(w, {
        'bin': {elf.name: elf.read_bytes()},
        'ayarlar': {'sistem.cfg': b'ekran=1280x800\nklavye=tr-q\n'},
        '': {REHBER.name: REHBER.read_bytes()},
    }, yonetici=True)


def ac(w):
    disk = kur(w)
    print('Seri giriş için giris yon yazın. Deneme parolası deneme43.', flush=True)
    subprocess.run(komut([
        '-display', 'gtk', '-kernel', str(IMAJ), '-monitor', 'none',
        '-nic', 'none', '-global', 'virtio-mmio.force-legacy=false',
        '-drive', f'file={disk},format=raw,if=none,id=d0',
        '-device', 'virtio-blk-device,drive=d0', '-serial', 'stdio',
        '-device', 'ramfb', *EK,
    ]), check=True)


if __name__ == '__main__':
    with TemporaryDirectory(dir='build', prefix='oku-') as td:
        ac(Path(td).resolve())
