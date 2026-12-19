"""Pi donanım kapısı. Geçici dosyalar her koşum için ayrı dizindedir."""
from contextlib import contextmanager
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

from arm_dtb import dugumler
from bekle import bekle, qmp_baglan
from calisma_dizini import calisma_dizini
from dalga12_kahin import Qmp
from rpi_birim import dene
from rpi_derle import derle, paketle
from rpi_dtb import agac
from smp_kahin import bellek, semboller, sayac


@contextmanager
def makine(w, imaj, dtb, ek=()):
    soket = w/'qmp'
    seri = w/'seri'
    seri.touch()
    (w/'kart.dtb').write_bytes(dtb)
    komut = ['qemu-system-aarch64', '-M', 'raspi3b', '-accel', 'tcg', '-no-reboot',
             '-display', 'none', '-serial', f'file:{seri}', '-kernel', imaj,
             '-dtb', w/'kart.dtb', '-qmp', f'unix:{soket},server=on,wait=off', *ek]
    with subprocess.Popen(komut) as p:
        try:
            with qmp_baglan(soket, p) as s, s.makefile('rwb', buffering=0) as f:
                yield Qmp(f, f), p, seri
        finally:
            p.terminate()
            p.wait(timeout=10)


def acilis(w, imaj):
    sim = semboller(w/'pi.elf')
    assert sim['_start'] == 0x80000
    with makine(w, imaj, agac()) as (q, p, seri):
        ham = bekle('Pi seri', seri.read_bytes, lambda b: b'CPU ' in b and b.endswith(b'\n'), surec=p)
        print(ham.decode(), flush=True)
        assert b'PLATFORM Pi 3\r\nCPU 4\r\n' in ham
        assert len(q.call('query-cpus-fast')) == 4
        for i in range(1, 4):
            assert sayac(q, w, 0x200100 + i*8) == i
            assert sayac(q, w, 0xd8 + i*8) == sim['_start']
        m = re.search(rb'KEMGU EL2 -> EL1 DTB (\d+)\r\n', ham)
        assert m and int(m[1]) == sayac(q, w, sim['kdl_dtb_adres'])
        d = int(m[1])
        boy = int.from_bytes(bellek(q, w, d+4, 4), 'big')
        assert 56 <= boy <= 0x200000
        dt = dugumler(bellek(q, w, d, boy))
        assert dt['/']['compatible'].startswith(b'raspberrypi,3-model-b\0')


def sinama():
    for kart in (3, 4):
        d = dugumler(agac(kart))
        assert d['/chosen']['stdout-path'].split(b':')[0].decode() in d
        assert len([y for y in d if y.startswith('/cpus/cpu@')]) == 4
    if os.name != 'posix':
        print('ATLANDI Pi ELF paylaşımlı kitaplık ve QEMU (POSIX gerekli)')
        return
    for derleyici in ('build/kemgu', 'build/codegen'):
        with calisma_dizini(prefix='pi-') as td:
            w = Path(td)
            dene(w, derleyici)
            imaj = derle(w, derleyici)
            paket = w/'rpi'
            imaj = paketle(imaj, paket)
            assert {p.name for p in paket.iterdir()} == {'kernel8.img', 'config.txt', 'dosyalar.txt'}
            ayar = (paket/'config.txt').read_text(encoding='ascii').splitlines()
            assert {'arm_64bit=1', 'enable_uart=1', 'kernel=kernel8.img', 'uart_2ndstage=1',
                    'init_uart_clock=48000000', 'dtoverlay=disable-bt'} <= set(ayar)
            if shutil.which('qemu-system-aarch64'):
                acilis(w, imaj)
            else:
                print('ATLANDI raspi3b (qemu-system-aarch64 yok)')


if __name__ == '__main__':
    if sys.argv[1:] == ['--imaj']:
        with calisma_dizini(prefix='pi-', soket=False) as td:
            print(paketle(derle(Path(td), 'build/kemgu'), Path('build/rpi')))
    elif len(sys.argv) == 1:
        sinama()
    else:
        sys.exit('rpi.py [--imaj]')
