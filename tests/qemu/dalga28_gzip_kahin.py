"""Konuk gzip açmayı zlib ile seçilen üç blok biçimi ve FAT imajıyla doğrular."""
from hashlib import sha256
import gzip
from pathlib import Path
from random import Random
import sys
import zlib

from boru_kahin import BoruConsole
from dalga12_fat import Fat
from dalga12_kahin import boot, fsck
from surec_imaj import imajlar


def gzip_yap(veri, seviye, strateji, tur):
    kodlayici = zlib.compressobj(seviye, zlib.DEFLATED, 31, 8, strateji)
    sonuc = kodlayici.compress(veri) + kodlayici.flush()
    assert (sonuc[10] >> 1) & 3 == tur
    assert gzip.decompress(sonuc) == veri
    return sonuc


def main(w):
    rast = Random(2028).randbytes(1024**2)
    metin = ('Günlük çalışma, ağaç ve iş.\n'.encode() * 40000)[:1024**2]
    sabit = bytes(range(127)) * 128
    kodlar = {'sakli.gz': gzip_yap(rast, 0, zlib.Z_DEFAULT_STRATEGY, 0),
              'dinamik.gz': gzip_yap(metin, 6, zlib.Z_DEFAULT_STRATEGY, 2),
              'sabit.gz': gzip_yap(sabit, 6, zlib.Z_FIXED, 1)}
    bozuk = bytearray(kodlar['sabit.gz'])
    bozuk[-8] ^= 1
    kodlar['bozuk.gz'] = bytes(bozuk)
    bozuk_boy = bytearray(kodlar['sakli.gz'])
    bozuk_boy[13] ^= 1
    kodlar['sakli-hata.gz'] = bytes(bozuk_boy)
    usb, nvme, sata = imajlar(w, kodlar)
    with boot(w, usb[0], nvme, sata, ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)
        c.run('cd /diskler/usb0p2/notlar')
        for ad in ('sakli', 'dinamik', 'sabit'):
            c.run(f'gzip_ac /diskler/usb0p2/bin/{ad}.gz {ad}.out', b'')
        c.run('gzip_ac /diskler/usb0p2/bin/bozuk.gz mevcut.out', b'HATA gzip CRC32\n')
        c.run('gzip_ac /diskler/usb0p2/bin/sakli-hata.gz mevcut.out', b'HATA gzip sakli blok uzunlugu\n')
        c.run('cat mevcut.out', b'HATA bulunamadi\n')
        c.shutdown()
    fat = Fat(usb[1].read())
    for ad, veri in zip(('sakli', 'dinamik', 'sabit'), (rast, metin, sabit), strict=True):
        assert fat.get(f'/NOTLAR/{ad}.out') == veri
        print(ad, len(veri), 'SHA-256', sha256(veri).hexdigest())
    fsck(w, usb[1], 'gzip')


if __name__ == '__main__':
    main(Path(sys.argv[1]).resolve())
