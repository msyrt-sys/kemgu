"""tar.gz birleşimi ve konukta üretilen USTAR yazımı için GNU tar kâhini."""
import gzip
from pathlib import Path
import subprocess
import sys

from boru_kahin import BoruConsole
from dalga12_fat import Fat
from dalga12_kahin import boot, fsck
from dalga28_arsiv_kahin import arsiv
from surec_imaj import imajlar


def main(w):
    tar, _, liste, beklenen = arsiv(w)
    sikisik = gzip.compress(tar, mtime=0)
    bozuk = bytearray(sikisik)
    bozuk[-8] ^= 1
    usb, nvme, sata = imajlar(w, {'ornek.tar.gz': sikisik, 'bozuk.tar.gz': bozuk})
    with boot(w, usb[0], nvme, sata, ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)
        c.run('cd /diskler/usb0p2/notlar')
        c.run('arsiv liste /diskler/usb0p2/bin/ornek.tar.gz', liste)
        c.run('arsiv ac /diskler/usb0p2/bin/bozuk.tar.gz', b'HATA gzip CRC32\n')
        c.run('cat metin.txt', b'HATA bulunamadi\n')
        c.run('arsiv ac /diskler/usb0p2/bin/ornek.tar.gz', b'')
        c.run('arsiv olustur sonuc.tar alt metin.txt', b'')
        c.run('arsiv olustur hata.tar metin.txt metin.txt', b'HATA arsiv uye adi yinelendi\n')
        c.run('cat hata.tar', b'HATA bulunamadi\n')
        c.shutdown()
    fat = Fat(usb[1].read())
    dosya = w / 'konuk.tar'
    dosya.write_bytes(fat.get('/NOTLAR/sonuc.tar'))
    satirlar = subprocess.check_output(['tar', '-tvf', dosya]).decode().splitlines()
    assert [s.split(maxsplit=5)[-1] for s in satirlar] == ['alt/', 'alt/veri.bin', 'metin.txt'], satirlar
    for ad, veri in beklenen.items():
        assert fat.get('/NOTLAR/' + ad) == veri
        assert subprocess.check_output(['tar', '-xOf', dosya, ad]) == veri
    fsck(w, usb[1], 'targz')
    print('TAR.GZ OK açma, yazma, GNU tar ve bayt eşitliği')


if __name__ == '__main__':
    main(Path(sys.argv[1]).resolve())
