"""Konuk ZIP yazıcısını Python zipfile, zlib ve unzip ile sınar."""
from pathlib import Path
from struct import unpack_from
import subprocess
import sys
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile
from zlib import decompress

from boru_kahin import BoruConsole
from dalga12_fat import Fat
from dalga12_kahin import boot
from surec_imaj import imajlar


def denetle(p, dosyalar, tur):
    subprocess.run(['unzip', '-tq', p], check=True)
    b = p.read_bytes()
    with ZipFile(p) as paket:
        assert set(paket.namelist()) == set(dosyalar)
        for g in paket.infolist():
            assert g.compress_type == tur
            assert paket.read(g) == dosyalar[g.filename]
            if tur == ZIP_DEFLATED:
                n, k = unpack_from('<HH', b, g.header_offset + 26)
                p0 = g.header_offset + 30 + n + k
                veri = b[p0:p0 + g.compress_size]
                assert veri[0] & 7 == 3
                assert decompress(veri, -15) == dosyalar[g.filename]


def kos(w):
    dosyalar = {'girdi.bin': bytes(range(256)) * 9 + b'x' * 260,
                'bos.txt': b''}
    u, n, s = imajlar(w, {}, dosyalar=dosyalar)
    with boot(w, u[0], n, s, ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)
        c.run('bagla --yazilabilir usb0p2')
        c.run('cd /diskler/usb0p2/veri')
        c.run('arsiv olustur bos.zip --deflate', b'HATA arsiv kaynak gerekli\n')
        c.run('arsiv olustur yine.zip --sakli girdi.bin girdi.bin', b'HATA ZIP yinelenen ad\n')
        c.run('arsiv olustur sakli.zip --sakli girdi.bin bos.txt')
        c.run('arsiv olustur deflate.zip --deflate girdi.bin bos.txt')
        c.run('arsiv liste deflate.zip', b'dosya 2564 girdi.bin\ndosya 0 bos.txt\n')
        c.run('sync')
    fat = Fat(u[1].read())
    for ad, tur in (('sakli.zip', ZIP_STORED), ('deflate.zip', ZIP_DEFLATED)):
        p = w / ad
        p.write_bytes(fat.get('/VERI/' + ad))
        denetle(p, dosyalar, tur)
    for ad in ('bos.zip', 'yine.zip'):
        try:
            fat.get('/VERI/' + ad)
        except KeyError:
            continue
        raise AssertionError(f'Başarısız işlem çıktı yazdı: {ad}')
    print('ZIP yazma: unzip, yerel başlık, sabit Huffman ve boş üye doğrulandı')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
