"""Kayıt denetleyicisini tam, eksik, kesik ve yasak satırlarla çalıştır."""
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
import sys

KOK = Path(__file__).resolve().parents[3]
G6 = KOK/'tools/g6'
sys.path.insert(0, str(KOK/'tests/qemu'))
from gorunum139 import duvar_rengi
from masa_ozet import ozetler


def dene():
    veri = Path(__file__).with_name('masa76.log.txt').read_bytes()
    # Dalga 76 seri biçiminin eski pencere kayıtlarını koru. Duvar örneği
    # simgelerin dışında kalır, PIL gerektirmeden aynı şeritlerden üret.
    rgb = b''.join(duvar_rengi(y).to_bytes(3, 'big')*1024 for y in range(768))
    veri = veri.replace(b'@DUVAR@', ozetler(rgb, 1024, 768, None)[0])
    satirlar = veri.splitlines(keepends=True)
    assert len([s for s in satirlar if s.startswith(b'EKRAN OZET')]) == 4
    with TemporaryDirectory(dir='build', prefix='gunluk76-') as tmp:
        yol = Path(tmp)/'seri.log'

        def kos(b, gecer=False):
            yol.write_bytes(b)
            r = subprocess.run([sys.executable, '-B', G6/'masaustu_denetle.py', yol, '--qemu'],
                               capture_output=True, check=False)
            assert (r.returncode == 0) == gecer, (r.stdout, r.stderr)

        kos(veri, True)
        for s in satirlar:
            kos(veri.replace(s, b'', 1))
        kos(veri[:-1])
        kos(veri+b'RAMDISK RED imza\n')
        kos(veri+b'PANIK: deney\n')
        kos(veri+b'MASAUSTU HAZIR 1024x768\n')
        kos(veri.replace(b'1024x768', b'800x600'))
        kos(veri[:-2]+b'x\n')
        kos(veri+satirlar[-4])
    print('H6 günlük tam, eksik, yarım ve yasak satır OK')


if __name__ == '__main__':
    dene()
