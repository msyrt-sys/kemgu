"""Konuğun yazdığı ext2 dosyalarını bağımsız e2fsprogs ile doğrular."""
from pathlib import Path
import subprocess
import sys
from uuid import UUID

from boru_kahin import BoruConsole
from dalga12_imaj import FAT_LEN, gpt
from dalga12_kahin import boot
from ext2_meta_kahin import imaj_yap
from surec_imaj import imajlar


LINUX = UUID('0FC63DAF-8483-4772-8E79-3D69D8477DE4')


def main(w):
    usb, nvme, _ = imajlar(w, {})
    fikstur = w / 'ext2'
    fikstur.mkdir()
    imaj = imaj_yap(fikstur, dosyalar={'alt/eski.txt': b'onceki uzun icerik\n'})
    boyut = imaj.stat().st_size
    with imaj.open('r+b') as f:
        f.truncate(FAT_LEN * 512)
    sata, = gpt(w / 'sata-ext2.img', [(imaj, 0, LINUX)])
    with boot(w, usb[0], nvme, sata, ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)
        c.run('bagla ext2-rw sata0p1 /mnt/veri', b'')
        c.run('yaz /mnt/veri/yeni.txt yeni-dosya', b'')
        c.run('yaz /mnt/veri/alt/eski.txt kisa', b'')
        c.run('cat /mnt/veri/alt/eski.txt', b'kisa\n')
        c.run('yaz /mnt/veri/olmayan/yok.txt olusmaz', b'HATA bulunamadi\n')
        c.run('yaz /mnt/veri/alt olusmaz', b'HATA dosya degil\n')
        c.shutdown()
    with sata.disk.open('rb') as f:
        f.seek(sata.start * 512)
        imaj.write_bytes(f.read(boyut))
    sonuc = subprocess.run(['e2fsck', '-fn', imaj], capture_output=True)
    assert sonuc.returncode == 0, (sonuc.stdout, sonuc.stderr)
    for yol, veri in (('/yeni.txt', b'yeni-dosya'), ('/alt/eski.txt', b'kisa')):
        cikti = subprocess.check_output(['debugfs', '-R', f'cat {yol}', imaj])
        assert cikti == veri, (yol, cikti)
    print('QEMU ext2: olusturma, ustune yazma, hata ve e2fsck/debugfs gecti')


if __name__ == '__main__':
    main(Path(sys.argv[1]).resolve())
