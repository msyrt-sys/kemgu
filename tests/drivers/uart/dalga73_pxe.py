"""KEMRAM1 doğrulaması, gerçek PXE açılışı ve iki fiziksel disk modelinin karması."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import file_digest
import os
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory

from dalga58_pxe import derle, uret, uefi_komutu, qemu_pty, SeriKosucu
from dalga12_imaj import DATA, ESP, gpt
from ramdisk import paket


def karma(yol):
    with yol.open('rb') as f:
        return file_digest(f, 'sha256').digest()


def pxe(w, agac):
    return uefi_komutu(w, '512M') + [
        '-netdev', f'user,id=lan,restrict=on,tftp={agac.resolve()},bootfile=KEMGU.EFI',
        '-device', 'virtio-net-pci,netdev=lan,bootindex=1', '-device', 'qemu-xhci,id=x']


def deney(w, kip, neden):
    d = w/kip
    d.mkdir()
    for ad in ('KEMGU.KGU', 'KEMGU.EFI'):
        shutil.copyfile(w/ad, d/ad)
    rd = bytearray((w/'KEMGU.RD').read_bytes())
    if kip == 'imzasiz':
        rd[64:128] = bytes(64)
    elif kip == 'karma':
        rd[-1] ^= 1
    elif kip == 'anahtar':
        rd = paket(w/'kaynak', w/'baska.key', 3)
    elif kip == 'eski':
        rd = paket(w/'kaynak', w/'test.key', 2)
    elif kip == 'kisa':
        rd = rd[:127]
    (d/'KEMGU.RD').write_bytes(rd)
    usb, nvme = d/'usb.img', d/'nvme.img'
    gpt(usb, [(w/'bos.fat', 0, ESP)])
    gpt(nvme, [(w/'bos.fat', 0, DATA)])
    once = [karma(p) for p in (usb, nvme)]
    komut = pxe(d, d)+['-no-reboot',
        '-drive', f'if=none,file={usb},format=raw,id=u',
        '-device', 'usb-storage,bus=x.0,drive=u,bootindex=2',
        '-drive', f'if=none,file={nvme},format=raw,id=n',
        '-device', 'nvme,drive=n,serial=K73']
    with qemu_pty(d, komut) as (_, qmp, hedef), (d/'seri.jsonl').open('w') as log:
        with SeriKosucu(hedef, log) as s:
            qmp.call('cont')
            v = s.bekle(sure=150).replace(b'\r\n', b'\n')
            assert v.count(b'KEMGU EFI GIRIS') == 1 and b'KEMGU EFI AG IMZA OK' in v
            assert b'DISK nvme0' in v and b'DISK usb0' in v, v[-1200:]
            assert b'\nacik\n' in s.komut('echo acik')
            durum = s.komut('sistem durum')
            diskler = s.komut('diskler')
            if neden:
                assert b'RAMDISK RED '+neden+b'\n' in v, (kip, v[-500:])
                assert b'RAMDISK ag' not in v+durum and b'/mnt/agram' not in v+diskler
                assert b'HATA' in s.komut('cat /mnt/agram/ilk.txt')
            else:
                satir = b'RAMDISK ag 67108864 imzali\n'
                assert satir in v and satir in durum and b'RAMDISK RED' not in v
                assert b'RAMDISK bagli /mnt/agram yazilabilir' in v
                assert b'BOLUM /mnt/agram 0 131072' in v and b'/mnt/agram yazilabilir' in diskler
                assert b'\nbaslangic\n' in s.komut('cat /mnt/agram/ilk.txt')
                assert b'HATA' not in s.komut('yaz /mnt/agram/son.txt deneme')
                assert b'\ndeneme\n' in s.komut('cat /mnt/agram/son.txt')
    assert once == [karma(p) for p in (usb, nvme)]
    print(w.name, kip, 'PXE, USB ve NVMe SHA-256 OK', flush=True)


def kos(w, c, kipler):
    derle(w, c)
    (w/'kaynak').mkdir()
    (w/'kaynak/ilk.txt').write_bytes(b'baslangic\n')
    for ad in ('test.key', 'baska.key'):
        (w/ad).write_bytes(os.urandom(32))
    from ramdisk import oku
    (w/'bos.fat').write_bytes(oku(w/'kaynak'))
    uret(w/'k.elf', w, w/'test.key', 3, '10.0.2.2', c, ramdisk=w/'bos.fat')
    with ThreadPoolExecutor(max_workers=3) as havuz:
        isler = [havuz.submit(deney, w, kip, neden) for kip, neden in (
            ('saglam', None), ('imzasiz', b'imza'), ('karma', b'karma'),
            ('anahtar', b'imza'), ('eski', b'surum'), ('kisa', b'boy'))
            if not kipler or kip in kipler]
        assert isler
        for islem in isler:
            islem.result()


if __name__ == '__main__':
    with TemporaryDirectory(dir='build', prefix='pxe73-') as tmp:
        for c in ('kemgu', 'codegen'):
            kos(Path(tmp)/c, c, sys.argv[1:])
