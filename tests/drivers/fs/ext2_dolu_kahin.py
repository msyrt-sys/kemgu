"""Disk ve inode tükenmesini gerçek ext2 imajında ve iki konukta sınar."""
from pathlib import Path
import re
import subprocess
import sys

from boru_kahin import BoruConsole
from dalga12_imaj import FAT_LEN, gpt
from dalga12_kahin import boot
from ext2_yaz_kahin import LINUX
from surec_imaj import imajlar


def sayac(imaj, alan):
    bilgi = subprocess.check_output(['debugfs', '-R', 'stats', imaj], stderr=subprocess.DEVNULL)
    return int(re.search(rb'^' + alan + rb':\s+(\d+)$', bilgi, re.MULTILINE)[1])


def dogrula(imaj):
    r = subprocess.run(['e2fsck', '-fn', imaj], capture_output=True)
    assert r.returncode == 0, (r.stdout, r.stderr)


def fikstur(w, inode):
    ad = 'inode' if inode else 'blok'
    kok = w / ad
    kok.mkdir()
    (kok / 'eski').write_bytes(b'koru')
    imaj = w / f'{ad}.img'
    with imaj.open('wb') as f:
        f.truncate(1024**2)
    subprocess.run(['mke2fs', '-q', '-F', '-t', 'ext2', '-b', '1024', '-m', '0',
                    '-N', '32', '-O', 'filetype', '-d', kok, imaj], check=True)
    veri = w / f'{ad}-doldur'
    komutlar = w / f'{ad}-debugfs.txt'
    if inode:
        veri.write_bytes(b'')
        adet = sayac(imaj, b'Free inodes')
        komutlar.write_text(''.join(f'write {veri} /i{i}\n' for i in range(adet)), encoding='utf-8')
        alan = b'Free inodes'
    else:
        bos = sayac(imaj, b'Free blocks')
        # 1 KiB blokta 12 doğrudan, 256 tek dolaylı, ardından çift dolaylı.
        kalan = bos - 2
        while kalan + 2 + (kalan - 268 + 255)//256 > bos:
            kalan -= 1
        veri.write_bytes(b'x' * (kalan * 1024))
        komutlar.write_text(f'write {veri} /doldur\n', encoding='utf-8')
        alan = b'Free blocks'
    subprocess.run(['debugfs', '-w', '-f', komutlar, imaj], check=True, capture_output=True)
    assert sayac(imaj, alan) == 0
    assert sayac(imaj, b'Free blocks' if inode else b'Free inodes') > 0
    dogrula(imaj)
    once = imaj.read_bytes()
    with imaj.open('r+b') as f:
        f.truncate(FAT_LEN*512)
    return imaj, once


def main(w):
    usb, nvme, sata = imajlar(w, {'ext2-dolu.elf': (w/'ext2-dolu.elf').read_bytes()})
    fiksturler = [fikstur(w, inode) for inode in (False, True)]
    bolumler = gpt(w/'usb-dolu.img', [(imaj, 0, LINUX) for imaj, _ in fiksturler])
    with boot(w, usb[0], nvme, sata, usb2=bolumler[0], ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)
        c.run('bagla ext2-rw usb1p1 /mnt/blok', b'')
        c.run('bagla ext2-rw usb1p2 /mnt/inode', b'')
        c.run('yaz /mnt/blok/yeni veri', b'HATA ext2 disk dolu\n')
        c.run('yaz /mnt/blok/eski degisti', b'HATA ext2 disk dolu\n')
        c.run('yaz /mnt/inode/yeni veri', b'HATA ext2 inode tukendi\n')
        c.run('mkdir /mnt/inode/yeni', b'HATA ext2 inode tukendi\n')
        c.run('calistir /diskler/usb0p2/bin/ext2-dolu.elf', b'[ext2-dolu.elf pid=1 cikis=0]\n')
        c.run('cat /mnt/blok/eski', b'koru\n')
        c.run('cat /mnt/inode/eski', b'koru\n')
        c.shutdown()
    for p, (imaj, once) in zip(bolumler, fiksturler):
        with p.disk.open('rb') as f:
            f.seek(p.start * 512)
            imaj.write_bytes(f.read(len(once)))
        dogrula(imaj)
        assert imaj.read_bytes() == once, p.no
    print('QEMU ext2: blok/inode tukendi, e2fsck temiz, iki bolum bayt esiti')


if __name__ == '__main__':
    main(Path(sys.argv[1]).resolve())
