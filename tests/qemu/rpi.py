"""Pi donanım kapısı. Geçici dosyalar her koşum için ayrı dizindedir."""
from contextlib import contextmanager
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

from arm_dtb import dugumler, kok_reg
from rpi_ekran import ekran
from bekle import bekle, qmp_baglan
from calisma_dizini import calisma_dizini
from rpi_birim import dene
from rpi_derle import derle, paketle
from rpi_dtb import agac
from rpi_qmp import Qmp, bellek, semboller, sayac


@contextmanager
def makine(w, imaj, dtb, ek=()):
    soket = w/'qmp'
    seri = w/'seri'
    seri.touch()
    (w/'kart.dtb').write_bytes(dtb)
    komut = ['qemu-system-aarch64', '-M', 'raspi3b', '-accel', 'tcg', '-no-reboot',
             '-trace', f'enable=sdcard_write_block,file={w}/sd.log',
             '-display', 'none', '-serial', 'stdio', '-kernel', imaj,
             '-dtb', w/'kart.dtb', '-qmp', f'unix:{soket},server=on,wait=off', *ek]
    with seri.open('wb') as fseri, subprocess.Popen(komut, stdin=subprocess.PIPE, stdout=fseri) as p:
        try:
            with qmp_baglan(soket, p) as s, s.makefile('rwb', buffering=0) as f:
                yield Qmp(f), p, seri
        finally:
            p.terminate()
            p.wait(timeout=10)


def komut(p, seri, satir):
    bas = len(seri.read_bytes())
    p.stdin.write(satir + b'\r')
    p.stdin.flush()
    return bekle('Pi komut', lambda: seri.read_bytes()[bas:], lambda b: b.endswith(b'pi> '), surec=p)


def acilis(w, imaj):
    sim = semboller(w/'pi.elf')
    assert sim['_start'] == 0x80000
    from rpi_sd import hazirla, denetle, komutlar
    disk = hazirla(w)
    with makine(w, imaj, agac(), ['-drive', f'if=sd,format=raw,file={disk}']) as (q, p, seri):
        ham = bekle('Pi seri', seri.read_bytes, lambda b: b'pi> ' in b, surec=p)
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
        ram = kok_reg(dt, dt['/memory@0'])[0][1]
        assert f'VC RAM {ram} KART 10494082 UART 3000000 ARM 700000000'.encode() in ham
        ekran(q, w, d, ram, 3000000)
        ilk = sayac(q, w, 0x200180)
        tik = bekle('CNTV PPI', lambda: sayac(q, w, 0x200180), lambda v: v >= ilk+4, sure=3, surec=p)
        print('CNTV ilerledi', ilk, tik, flush=True)
        yanit = komut(p, seri, b'donanim rapor')
        assert b'PLATFORM Pi 3\r\nCPU 4\r\n' in yanit
        for a, n in kok_reg(dt, dt['/memory@0']):
            assert f'BELLEK {a} {n}\r\n'.encode() in yanit, yanit
        assert b'Bilinmeyen' in komut(p, seri, b'donanim')
        assert b'Satir uzun' in komut(p, seri, b'x'*128)
        assert b'yardim | donanim rapor' in komut(p, seri, b'yardix\x7fm')
        komutlar(q, p, seri, komut, False)
        assert dt['/']['compatible'].startswith(b'raspberrypi,3-model-b\0')


    denetle(disk, False, w)
    rw = w/'rw'
    rw.mkdir()
    with makine(rw, imaj, agac(yaz=True), ['-drive', f'if=sd,format=raw,file={disk}']) as (q, p, seri):
        ham = bekle('Pi RW', seri.read_bytes, lambda b: b'pi> ' in b, surec=p)
        assert b'HS=1 RW' in ham
        komutlar(q, p, seri, komut, True)
    denetle(disk, True, rw)
    bozuk = w/'bozuk'
    bozuk.mkdir()
    with disk.open('r+b') as f:
        f.seek(2048*512+13)
        f.write(bytes(1))
    with makine(bozuk, imaj, agac(yaz=True), ['-drive', f'if=sd,format=raw,file={disk}']) as (q, p, seri):
        ham = bekle('Bozuk BPB', seri.read_bytes, lambda b: b'pi> ' in b, surec=p)
        assert b'SD HATA' in ham and b'FAT32 /diskler' not in ham
        assert b'SD hata' in komut(p, seri, b'oku /diskler/sd0p1/merhaba.txt')
    assert not (bozuk/'sd.log').read_bytes()


def sinama():
    subprocess.run(['bash', 'otomasyon/chatgpt/dogrula.sh', 'tests/drivers/rpi/pcie_test.kem'], check=True)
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
