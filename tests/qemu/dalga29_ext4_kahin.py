"""QEMU konuğundaki ext4 okumasını mke2fs ve debugfs ile ölçer."""
from hashlib import sha256
import os
from pathlib import Path
import subprocess
import sys

from ag_arac_kahin import komut
from boru_kahin import BoruConsole
from dalga12_fat import Fat
from dalga12_imaj import gpt, DATA
from dalga12_kahin import boot, wait_for
from surec_elf import derle
from surec_imaj import imajlar


def dosya_yap(w):
    kok = w / 'dizin'
    kok.mkdir()
    (kok / 'alt').mkdir()
    (kok / 'alt' / 'ad.txt').write_bytes('Ağaç ve İş\n'.encode())
    with (kok / 'parcali.bin').open('wb') as f:
        for i in range(9):
            f.seek(2048 * i)
            f.write(bytes(1 + ((i + j) % 250) for j in range(1024)))
    imaj = w / 'ext4.img'
    with imaj.open('wb') as f:
        f.truncate(64 * 1024 * 1024)
    subprocess.run(['mke2fs', '-q', '-F', '-t', 'ext4', '-b', '1024', '-O', '^dir_index', '-d', str(kok), str(imaj)], check=True)
    veri = subprocess.check_output(['debugfs','-R','cat /parcali.bin',imaj], stderr=subprocess.DEVNULL)
    assert veri == (kok / 'parcali.bin').read_bytes()
    inode = subprocess.check_output(['debugfs','-R','stat /parcali.bin',imaj], stderr=subprocess.DEVNULL)
    assert b'(ETB' in inode, inode
    return imaj, veri, inode.rsplit(b'EXTENTS:',1)[-1].strip()


def kos(w):
    imaj, veri, extent = dosya_yap(w)
    elf = w / 'kedi.elf'
    derle(os.environ['SUREC_KAHIN_DERLEYICI'], Path('test/kullanici/kedi.kem'), elf)
    usb, _, sata = imajlar(w, {elf.name: elf.read_bytes()})
    nvme, = gpt(w/'ext4-nvme.img', [(imaj, 0, DATA)])
    once = sha256(nvme.read()).hexdigest()
    with boot(w, usb[0], nvme, sata, ag_aygitlari=('-nic','none')) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)
        komut(c, 'bagla --yazilabilir usb0p2')
        komut(c, 'cd /diskler/usb0p2')
        komut(c, 'bagla ext4 nvme0p1 /mnt/deney')
        assert b'ad.txt\n' in komut(c, 'ls /mnt/deney/alt')
        assert 'Ağaç ve İş\n'.encode() in komut(c, 'cat /mnt/deney/alt/ad.txt')
        komut(c, 'kedi /mnt/deney/parcali.bin > ext.txt')
        bas = seri.stat().st_size
        c.input('yaz /mnt/deney/alt/ad.txt degis')
        cikti = wait_for(p, lambda: (x if (x := seri.read_bytes()[bas:]).endswith(b'KABUK_HAZIR\n') else None))
        assert b'HATA ext4 salt okunur' in cikti, cikti
    assert Fat(usb[1].read()).get('/ext.txt') == veri
    assert sha256(nvme.read()).hexdigest() == once
    print(f'ext4 extent: {extent.decode()} · {len(veri)} bayt debugfs ile aynı', flush=True)


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
