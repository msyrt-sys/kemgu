"""Konuğun oluşturduğu sembolik bağları debugfs ve e2fsck ile denetler."""
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
from uuid import UUID

from boru_kahin import BoruConsole
from dalga12_imaj import FAT_LEN, gpt
from dalga12_kahin import boot
from ext2_meta_kahin import debugfs, imaj_yap
from surec_imaj import imajlar


LINUX = UUID('0FC63DAF-8483-4772-8E79-3D69D8477DE4')
KISA = 'alt/veri.txt'
UZUN = './' * 30 + KISA
VERI = b'sembolik bag icerigi\n'


def kos(w):
    usb, nvme, _ = imajlar(w, {'echo.elf': (w/'echo.elf').read_bytes()})
    fikstur = w/'ext2'
    fikstur.mkdir()
    imaj = imaj_yap(fikstur, dosyalar={KISA: VERI})
    boyut = imaj.stat().st_size
    with imaj.open('r+b') as f:
        f.truncate(FAT_LEN * 512)
    sata, = gpt(w/'sata-ext2.img', [(imaj, 0, LINUX)])
    # Kılavuzdaki SATA örneği iç diskte yazma yetkisi vermez.
    once = sha256(sata.disk.read_bytes()).digest()
    # Aynı dosya sistemi çıkarılabilir imajda yazılabilir.
    bolum, = gpt(w/'usb-ext2.img', [(imaj, 0, LINUX)])
    with boot(w, usb[0], nvme, sata, usb2=bolum, ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)
        ret = f'BOLUM RET ahci0 lba={sata.start} adet={sata.count}\nHATA ic disk salt okunur\n'
        c.run('bagla ext2-rw sata0p1 /mnt/veri', ret.encode())
        assert sha256(sata.disk.read_bytes()).digest() == once
        c.run('bagla ext2-rw usb1p1 /mnt/veri', b'')
        c.run('cd /mnt/veri', b'')
        c.run('bag -s alt/veri.txt kisa', b'')
        c.run('okubag kisa', b'alt/veri.txt\n')
        c.run('cat kisa', VERI)
        c.run(f'bag -s {UZUN} uzun', b'')
        c.run('okubag uzun', UZUN.encode()+b'\n')
        c.run('cat uzun', VERI)
        c.run('bag -s /alt dizin', b'')
        c.run('cat dizin/veri.txt', VERI)
        c.run('bag -s eksik kirik', b'')
        c.run('okubag kirik', b'eksik\n')
        c.run('cat kirik', b'HATA bulunamadi\n')
        c.run('bag -s ikinci birinci', b'')
        c.run('bag -s birinci ikinci', b'')
        c.run('okubag birinci', b'ikinci\n')
        c.run('cat birinci', b'HATA ELOOP\n')
        c.run('echo degismez > birinci', b'HATA yonlendirme -40\n')
        c.run('bag -s birinci kisa', b'HATA var\n')
        c.run('okubag alt/veri.txt', b'HATA sembolik bag degil\n')
        c.run('bag -s alt/veri.txt /ev/olmaz', b'HATA sembolik bag icin ext2 gerekli\n')
        c.run('bag -s /alt silinecek', b'')
        c.run('sil silinecek', b'')
        c.run('cat dizin/veri.txt', VERI)
        c.shutdown()
    with bolum.disk.open('rb') as f:
        f.seek(bolum.start*512)
        imaj.write_bytes(f.read(boyut))
    sonuc = subprocess.run(['e2fsck', '-fn', imaj], capture_output=True)
    assert sonuc.returncode == 0, (sonuc.stdout, sonuc.stderr)
    for ad, hedef in (('kisa', KISA), ('dizin', '/alt'), ('kirik', 'eksik'), ('birinci', 'ikinci')):
        veri = debugfs(imaj, f'stat /{ad}')
        assert 'Type: symlink' in veri and f'Fast link dest: "{hedef}"' in veri, veri
    veri = debugfs(imaj, 'stat /uzun')
    assert 'Type: symlink' in veri and 'Blockcount: 2' in veri, veri
    assert subprocess.check_output(['debugfs', '-R', 'cat /uzun', imaj]) == UZUN.encode()
    assert debugfs(imaj, 'cat /alt/veri.txt').encode() == VERI
    print('EXT2 BAG OK debugfs kısa ve bloklu hedef, e2fsck temiz, ELOOP ve -40')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
