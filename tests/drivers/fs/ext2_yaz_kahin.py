"""Konuğun yazdığı ext2 dosyalarını bağımsız e2fsprogs ile doğrular."""
from hashlib import sha256
from pathlib import Path
from random import Random
import subprocess
import sys
from uuid import UUID

from boru_kahin import BoruConsole
from dalga12_imaj import FAT_LEN, gpt
from dalga12_kahin import boot
from ext2_meta_kahin import imaj_yap
from surec_imaj import imajlar


LINUX = UUID('0FC63DAF-8483-4772-8E79-3D69D8477DE4')


def main(w, senaryo):
    buyuk = Random(2028).randbytes(16 * 1024**2) if senaryo == 'dizin' else b''
    usb, nvme, _ = imajlar(w, {'buyuk.bin': buyuk} if buyuk else {})
    fikstur = w / 'ext2'
    fikstur.mkdir()
    imaj = imaj_yap(fikstur, mib=24 if buyuk else 12, dosyalar={'alt/eski.txt': b'onceki uzun icerik\n'})
    boyut = imaj.stat().st_size
    with imaj.open('r+b') as f:
        f.truncate(FAT_LEN * 512)
    sata, = gpt(w / 'sata-ext2.img', [(imaj, 0, LINUX)])
    # Kılavuzdaki SATA örneği iç diskte yazma yetkisi vermez.
    once = sha256(sata.disk.read_bytes()).digest()
    # Aynı dosya sistemi çıkarılabilir imajda yazılabilir.
    bolum, = gpt(w / 'usb-ext2.img', [(imaj, 0, LINUX)])
    with boot(w, usb[0], nvme, sata, usb2=bolum, ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)
        ret = f'BOLUM RET ahci0 lba={sata.start} adet={sata.count}\nHATA ic disk salt okunur\n'
        c.run('bagla ext2-rw sata0p1 /mnt/veri', ret.encode())
        assert sha256(sata.disk.read_bytes()).digest() == once
        c.run('bagla ext2-rw usb1p1 /mnt/veri', b'')
        c.run('yaz /mnt/veri/yeni.txt yeni-dosya', b'')
        c.run('yaz /mnt/veri/alt/eski.txt kisa', b'')
        c.run('cat /mnt/veri/alt/eski.txt', b'kisa\n')
        c.run('yaz /mnt/veri/olmayan/yok.txt olusmaz', b'HATA bulunamadi\n')
        c.run('yaz /mnt/veri/alt olusmaz', b'HATA dosya degil\n')
        if buyuk:
            c.run('mkdir /mnt/veri/yeni', b'')
            c.run('mkdir /mnt/veri/diger', b'')
            c.run('yaz /mnt/veri/yeni/sil.txt silinecek', b'')
            c.run('rmdir /mnt/veri/yeni', b'HATA dizin bos degil\n')
            c.run('sil /mnt/veri/yeni/sil.txt', b'')
            c.run('rmdir /mnt/veri/yeni', b'')
            c.run('mv /mnt/veri/yeni.txt /mnt/veri/diger/yeniden.txt', b'')
            c.run('mv /mnt/veri/alt /mnt/veri/diger', b'')
            c.run('cat /mnt/veri/diger/alt/eski.txt', b'kisa\n')
            c.run('mv /mnt/veri/diger /mnt/veri/diger/alt', b'HATA dizin kendi altina tasinamaz\n')
            c.run('cp /diskler/usb0p2/bin/buyuk.bin /mnt/veri/buyuk.bin', b'')
        c.shutdown()
    with bolum.disk.open('rb') as f:
        f.seek(bolum.start * 512)
        imaj.write_bytes(f.read(boyut))
    sonuc = subprocess.run(['e2fsck', '-fn', imaj], capture_output=True)
    assert sonuc.returncode == 0, (sonuc.stdout, sonuc.stderr)
    onek = '/diger' if buyuk else ''
    dosya = '/diger/yeniden.txt' if buyuk else '/yeni.txt'
    for yol, veri in ((dosya, b'yeni-dosya'), (onek + '/alt/eski.txt', b'kisa')):
        cikti = subprocess.check_output(['debugfs', '-R', f'cat {yol}', imaj])
        assert cikti == veri, (yol, cikti)
    if buyuk:
        stat = subprocess.check_output(['debugfs', '-R', 'stat /buyuk.bin', imaj])
        assert b'(IND)' in stat and b'(DIND)' in stat, stat
        dump = w / 'buyuk-dump.bin'
        subprocess.run(['debugfs', '-R', f'dump /buyuk.bin {dump}', imaj], check=True)
        beklenen = sha256(buyuk).hexdigest()
        assert sha256(dump.read_bytes()).hexdigest() == beklenen
        print(f'QEMU ext2: dizin, tasima ve 16 MiB SHA-256 {beklenen}')
    else:
        print('QEMU ext2: olusturma, ustune yazma, hata ve e2fsck/debugfs gecti')


if __name__ == '__main__':
    main(Path(sys.argv[1]).resolve(), sys.argv[2])
