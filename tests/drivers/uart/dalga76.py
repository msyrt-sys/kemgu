"""H6. Yalıtılmış x86 PXE konuğu ve seri konsol."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic
import os

from dalga73_pxe import derle, pxe, qemu_pty, SeriKosucu, uret
from ovmf_gop_kipi import gop_kipi
from ramdisk import TEL
from surec_elf import derle as elf


def boyut(d):
    # Python: len(paket) - (64 bayt başlık + 64 bayt imza).
    uygulama = (d/'rd/KEMGU/MASAUSTU.ELF').stat().st_size
    paket = (d/'KEMGU.RD').stat().st_size
    assert 0 < uygulama < paket-128 <= TEL, (uygulama, paket)
    return uygulama, paket


def hazirla(w, c):
    w.mkdir(parents=True)
    with ThreadPoolExecutor(2) as havuz:
        cekirdek = havuz.submit(derle, w, c)
        elf('build/'+c, Path('test/kullanici/masaustu.kem'), w/'masa.elf')
        cekirdek.result()
    (w/'test.key').write_bytes(os.urandom(32))


def paketle(w, c, kip):
    d = w/kip
    k = d/'rd/KEMGU'
    k.mkdir(parents=True)
    (k/'ILK.TXT').write_bytes(b'ok')
    if kip != 'bos':
        (k/'MASAUSTU.ELF').write_bytes((w/'masa.elf').read_bytes())
    uret(w/'k.elf', d, w/'test.key', 3, '10.0.2.2', c, ramdisk=k.parent)
    if kip != 'bos':
        print(c, kip, 'ELF ve KEMRAM1', *boyut(d), flush=True)
    return d


def olc(w, c, kip):
    d = paketle(w, c, kip)
    cmd = pxe(d, d)+['-no-reboot']
    cmd[cmd.index('-vga')+1] = 'std'
    gop_kipi(d/'vars.fd', (1024, 768))
    with qemu_pty(d, cmd) as (_, q, hedef), (d/'seri.jsonl').open('w') as log, SeriKosucu(hedef, log) as s:
        t = monotonic()
        q.call('cont')
        v = s.bekle(sure=150)
        assert v.count(b'KEMGU EFI GIRIS') == 1 and b'KEMGU EFI AG IMZA OK' in v
        assert b'RAMDISK ag 67108864 imzali' in v
        print(c, kip, 'kabuk saniye', round(monotonic()-t, 2), flush=True)
        liste = s.komut('ls /mnt/agram/KEMGU')
        assert (b'\nMASAUSTU.ELF\n' in liste) == (kip != 'bos'), liste[-160:]
        assert b'HATA masaustu sistem dosyasi veya ekran yok' in s.komut('masaustu ac')


def kos(c):
    with TemporaryDirectory(dir='build', prefix='masa76-') as tmp:
        w = Path(tmp)/c
        hazirla(w, c)
        for kip in ('bos', 'dolu'):
            olc(w, c, kip)


if __name__ == '__main__':
    with ThreadPoolExecutor(2) as havuz:
        list(havuz.map(kos, ('kemgu', 'codegen')))
