"""Konak dosya sistemi denetçileri, biçimleme sınırı ve konukta yeniden kullanım."""
from hashlib import sha256
import os
from pathlib import Path
import subprocess
import sys

from boru_kahin import BoruConsole
from dalga12_fat import Fat
from dalga12_imaj import DATA, gpt
from dalga12_kahin import boot
from surec_imaj import imajlar


def denetle(w, a, b):
    fat = w / 'denetle.fat'
    ext2 = w / 'denetle.ext2'
    fat.write_bytes(a.read())
    ext2.write_bytes(b.read())
    subprocess.run(['fsck.fat', '-n', fat], check=True)
    kontrol = subprocess.run(['e2fsck', '-fn', ext2], check=True, capture_output=True,
                             text=True, env={**os.environ, 'LC_ALL': 'C'})
    print(kontrol.stdout, end='')
    # e2fsck 1.47 sayaç düzeltmesini reddeden -n koşumunda da rc=0 döndü.
    assert 'Fix?' not in kontrol.stdout and 'Fix?' not in kontrol.stderr, kontrol.stdout + kontrol.stderr
    return fat, ext2


def kos(w):
    u, _, s = imajlar(w, {})
    bos = w / 'bos.img'
    with bos.open('wb') as f:
        f.truncate(64 * 1024**2)
    nvme, ikinci = gpt(w / 'bicim-nvme.img', [(bos, 0, DATA), (bos, 0, DATA)])
    once = sha256(nvme.disk.read_bytes()).digest()
    # İç diskte ham biçimleme yasak. İki veri bölümü ikinci QEMU USB imajında.
    disk = w / 'bicim-usb.img'
    a, b = gpt(disk, [(bos, 0, DATA), (bos, 0, DATA)])
    sinir = b'BOLUM SINIRI\0'
    with disk.open('r+b') as f:
        f.seek((a.start - 1) * 512)
        f.write(sinir)
    with boot(w, u[0], nvme, s, usb2=a, ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)
        c.run('bicimle fat32 nvme0p1', b'BOLUM RET nvme0 lba=2048 adet=8\nHATA ic disk salt okunur\n')
        c.run('bicimle ext2 nvme0p2', f'BOLUM RET nvme0 lba={ikinci.start} adet=8\nHATA ic disk salt okunur\n'.encode())
        assert sha256(nvme.disk.read_bytes()).digest() == once
        c.run('bicimle ext2 usb0p1', b'HATA ESP veya gecersiz bolum\n')
        c.run('bicimle fat32 usb1p9', b'HATA bicimlenecek bolum bulunamadi\n')
        c.run('bicimle ext2x usb1p1', b'HATA bicimle fat32|ext2 <bolum>\n')
        c.run('bicimle fat32 usb1p1')
        c.run('bicimle ext2 usb1p2')
        denetle(w, a, b)
        c.run('bicimle ext2 usb1p1', b'HATA bicimlenecek bolum bagli\n')
        c.run('bagla --yazilabilir usb1p1')
        c.run('bagla ext2-rw usb1p2 /mnt/a')
        c.run('yaz /diskler/usb1p1/t.txt fat')
        c.run('yaz /mnt/a/t.txt ext2')
        c.run('cat /diskler/usb1p1/t.txt', b'fat\n')
        c.run('cat /mnt/a/t.txt', b'ext2\n')
        c.run('sync')
    fat, ext2 = denetle(w, a, b)
    assert Fat(fat.read_bytes()).get('/t.txt') == b'fat'
    assert subprocess.check_output(['debugfs', '-R', 'cat /t.txt', ext2]) == b'ext2'
    with disk.open('rb') as f:
        f.seek((a.start - 1) * 512)
        assert f.read(len(sinir)) == sinir
    print('FAT32 ve ext2 biçimleme, bölüm sınırı ve yeniden kullanım doğrulandı')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
