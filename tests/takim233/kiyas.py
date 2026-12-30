"""İsteğe bağlı eşli ölçüm. Uzun ARM derlemesi 30 saniyelik kapının dışında."""
from array import array
from collections import Counter
from hashlib import sha256
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from threading import Timer
from time import monotonic
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tests/qemu'))
import ag_arac_kahin as ag
import dalga53_arm_llvm as arm
from psf_kahin import kabuk_goruntu, karsilastir
import uretim233


def bagla(w):
    # İki kolda da aynı clang seçenekleri ve Dalga 52 nesne deposu.
    depo = w / 'ortak'
    depo.mkdir()
    ozetler = set()
    with patch.dict(os.environ, KEMGU_ARM_DENEY_DEPO=str(depo), KEMGU_CEKIRDEK_ONBELLEK='1'):
        for i, kip in enumerate(('soğuk', 'önce', 'sonra', 'sonra', 'önce')):
            alt = w / str(i)
            alt.mkdir()
            with patch.object(uretim233, 'depo', return_value=None if kip == 'önce' else depo), \
                    patch.object(subprocess, 'run', wraps=subprocess.run) as kos:
                bas = monotonic()
                yol = arm.elf_derle(alt, 'build/codegen', arm.GIRIS)
                sn = monotonic() - bas
            ozet = sha256(yol.read_bytes()).hexdigest()
            ozetler.add(ozet)
            say = Counter(Path(c.args[0][0]).name for c in kos.call_args_list)
            print('ELF', kip, f'{sn:.3f}', sum(say.values()), dict(say), ozet, flush=True)
    if len(ozetler) != 1:
        raise ValueError('ELF çıktıları farklı')


def seri(w):
    c = SimpleNamespace(ser=w / 'seri', p=None)
    c.ser.touch()
    yanit = b'OK\nKABUK_HAZIR\n'

    def gonder(_):
        def yaz():
            with c.ser.open('ab') as f:
                f.write(yanit)
        c.isci = Timer(.075, yaz)
        c.isci.start()

    c.input = gonder
    bekle = ag.wait_for
    for _ in range(3):
        for kip in ('önce', 'sonra'):
            def izle(*args, **kw):
                if kip == 'önce':
                    kw.pop('bildirim', None)
                return bekle(*args, **kw)
            with patch.object(ag, 'wait_for', izle), \
                    patch.object(Path, 'read_bytes', autospec=True, side_effect=Path.read_bytes) as oku:
                bas = monotonic()
                for _ in range(10):
                    if ag.komut(c, 'ls') != yanit:
                        raise ValueError('Seri çıktı farklı')
                    c.isci.join()
                print('UART', kip, f'{monotonic()-bas:.3f}', oku.call_count, flush=True)


def kare():
    yazi = 'KEMGU-OS kabuk v0\nDISK AHCI\nKABUK_HAZIR\n' + '> echo Ağaç İş\nAğaç İş\nHATA bulunamadi\n' * 21
    for gen, yuk in ((640, 480), (1024, 768), (1280, 800)):
        def uret():
            return kabuk_goruntu(yazi, 'ls /', 3, gen=gen, yuk=yuk)
        ham = array('I', uret()).tobytes()
        px = bytearray(3*gen*yuk)
        for i, k in enumerate((2, 1, 0) if sys.byteorder == 'little' else (1, 2, 3)):
            px[i::3] = ham[k::4]
        px = bytes(px)
        for _ in range(3):
            bas = monotonic()
            for _ in range(12):
                if karsilastir(px, uret(), gen) != (0, None):
                    raise ValueError('RGB çıktısı farklı')
            print('RGB', gen, yuk, f'{monotonic()-bas:.4f}', sha256(px).hexdigest(), flush=True)


if __name__ == '__main__':
    with TemporaryDirectory(dir='build') as dizin:
        seri(Path(dizin))
        kare()
        bagla(Path(dizin))
