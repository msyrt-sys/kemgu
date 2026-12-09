"""Konuğun yeni gzip dosyalarını GNU gunzip ile doğrula."""
from pathlib import Path
from random import Random
import subprocess
import sys

from boru_kahin import BoruConsole
from dalga12_fat import Fat
from dalga12_kahin import boot, fsck
from surec_imaj import imajlar


def main(w):
    girdiler = {'rast.bin': Random(28).randbytes(1024**2), 'metin.txt': b'',
                'bos.txt': b''}
    # Sabit kod ve uzunluk kodu tablolarındaki tüm uzunluk aralıklarını kullan.
    girdiler['metin.txt'] = b''.join(bytes([k%254+1])*(k+1)+b'\xff'
                                    for k in range(3, 270))*4
    usb, nvme, sata = imajlar(w, girdiler)
    with boot(w, usb[0], nvme, sata, ag_aygitlari=('-nic','none')) as (q,p,seri):
        c = BoruConsole(w,q,p,seri)
        c.run('cd /diskler/usb0p2/bin')
        c.run('gzip rast.bin rast.gz')
        c.run('gzip metin.txt')
        c.run('gzip bos.txt')
        c.run('gzip yok.txt cikti.gz', b'HATA bulunamadi\n')
        c.run('gzip metin.txt metin.txt', b'HATA kaynak ve hedef ayni\n')
        c.run('cat cikti.gz', b'HATA bulunamadi\n')
        c.shutdown()
    fat = Fat(usb[1].read())
    for giris, cikis in [('rast.bin', 'rast.gz'), ('metin.txt', 'metin.txt.gz'),
                         ('bos.txt', 'bos.txt.gz')]:
        gz = w/cikis
        veri = fat.get('/BIN/'+cikis)
        gz.write_bytes(veri)
        assert veri[10]&7 == 3
        subprocess.run(['gunzip','-t',gz],check=True)
        assert subprocess.check_output(['gunzip','-c',gz]) == girdiler[giris]
        if giris == 'metin.txt':
            assert len(veri) < len(girdiler[giris])//20, len(veri)
    fsck(w, usb[1], 'gzip-yaz')
    print('GZIP YAZ: gunzip -t, 1 MiB rastgele veri, uzunluk kodları, boş dosya')


if __name__ == '__main__':
    main(Path(sys.argv[1]).resolve())
