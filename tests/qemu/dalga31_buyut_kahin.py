"""GPT'nin iki kopyası ve çevrimdışı ext2 büyümesi için konak kâhini."""
import os
from pathlib import Path
import re
import struct
import subprocess
import sys
import zlib

from boru_kahin import BoruConsole
from dalga12_imaj import Parti, SECTOR
from dalga12_kahin import boot
from surec_imaj import imajlar

KAPASITE = 262144
ILK = 2048
ESKI = 32768
YENI = 65536
KOMSU = 131072
KOMSU_VERI = b'KOMSU BOLUM\x00'


def konak(*komut):
    sonuc = subprocess.run(komut, capture_output=True, text=True,
                           env={**os.environ, 'LC_ALL': 'C'})
    assert sonuc.returncode == 0, (komut, sonuc.stdout, sonuc.stderr)
    return sonuc.stdout + sonuc.stderr


def disk_tablosu(disk):
    tablolar = []
    with disk.open('rb') as f:
        mbr = f.read(SECTOR)
        for lba, digeri in ((1, KAPASITE - 1), (KAPASITE - 1, 1)):
            f.seek(lba * SECTOR)
            h = bytearray(f.read(SECTOR))
            imza, surum, boy, crc = struct.unpack_from('<8sIII', h)
            assert (imza, surum, boy) == (b'EFI PART', 0x10000, 92)
            struct.pack_into('<I', h, 16, 0)
            assert zlib.crc32(h[:boy]) == crc, (lba, 'başlık CRC')
            assert struct.unpack_from('<QQ', h, 24) == (lba, digeri)
            tablo, n, adim, crc = struct.unpack_from('<QIII', h, 72)
            assert (tablo, n, adim) == (2 if lba == 1 else KAPASITE - 33, 128, 128)
            f.seek(tablo * SECTOR)
            girdiler = f.read(n * adim)
            assert zlib.crc32(girdiler) == crc, (lba, 'tablo CRC')
            struct.pack_into('<I', h, 88, 0)
            tablolar.append((bytes(h), girdiler))
    assert tablolar[0][1] == tablolar[1][1], 'GPT kopyaları farklı'
    return (mbr, tablolar[0][0], tablolar[1][0]), tablolar[0][1]


def kos(w):
    u, _, sata = imajlar(w, {})
    belge = w / 'girdi'
    belge.mkdir()
    (belge / 'koru.txt').write_bytes(b'bu veri kalir')
    ext = w / 'once.ext2'
    with ext.open('wb') as f:
        f.truncate(ESKI * SECTOR)
    konak('mke2fs', '-q', '-F', '-t', 'ext2', '-b', '4096', '-g', '32768', '-d', belge, ext)
    disk = w / 'buyut-nvme.img'
    with disk.open('wb') as f:
        f.truncate(KAPASITE * SECTOR)
    konak('sgdisk', '-n', f'1:{ILK}:{ILK + ESKI - 1}', '-c', '1:KORU',
          '-n', f'2:{KOMSU}:{KOMSU + ESKI - 1}', '-c', '2:KOMSU', disk)
    with disk.open('r+b') as f:
        f.seek(ILK * SECTOR)
        f.write(ext.read_bytes())
        f.seek(KOMSU * SECTOR)
        f.write(KOMSU_VERI)
    once_basliklar, once = disk_tablosu(disk)
    nw = Parti(disk, 1, ILK, ESKI, b'', 2)
    with boot(w, u[0], nw, sata, ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)
        c.run('ext2_buyut nvme0 1', b'HATA ext2 buyume alani yok\n')
        c.run('bolumle buyut nvme0 1 32768', b'HATA GPT yeni boyut daha buyuk olmali\n')
        c.run('bolumle buyut nvme0 1 150000', b'HATA cakisan bolumler\n')
        assert disk_tablosu(disk) == (once_basliklar, once), 'reddedilen komut GPT yazdı'
        c.run('bolumle buyut nvme0 1 65536')
        c.run('bolumle listele nvme0', b'GPT 1 2048 65536\nGPT 2 131072 32768\n')
        c.run('ext2_buyut nvme0 1', b'EXT2 BLOK 8192\n')
        c.run('bagla ext2-rw nvme0p1 /mnt/a')
        c.run('bolumle buyut nvme0 1 98304', b'HATA GPT bolumu bagli\n')
        c.run('ext2_buyut nvme0 1', b'HATA ext2 bolumu bagli\n')
        c.run('cat /mnt/a/koru.txt', b'bu veri kalir\n')
        c.run('yaz /mnt/a/yeni.txt yeni')
        c.run('sync')
    basliklar, tablo = disk_tablosu(disk)
    beklenen = bytearray(once)
    struct.pack_into('<Q', beklenen, 40, ILK + YENI - 1)
    assert basliklar == once_basliklar and tablo == beklenen, 'boyut dışındaki GPT alanı değişti'
    rapor = konak('sgdisk', '-p', '-v', disk)
    assert 'No problems found.' in rapor and re.search(r'^\s*1\s+2048\s+67583\s', rapor, re.M), rapor
    with disk.open('rb') as f:
        f.seek(KOMSU * SECTOR)
        assert f.read(len(KOMSU_VERI)) == KOMSU_VERI
    son = w / 'sonra.ext2'
    son.write_bytes(Parti(disk, 1, ILK, YENI, b'', 2).read())
    rapor = konak('e2fsck', '-fn', son)
    assert 'Fix?' not in rapor, rapor
    assert re.search(r'^Block count:\s+8192$', konak('debugfs', '-R', 'stats', son), re.M)
    for ad, veri in (('koru.txt', b'bu veri kalir'), ('yeni.txt', b'yeni')):
        assert subprocess.check_output(['debugfs', '-R', f'cat /{ad}', son]) == veri
    print('GPT kopyaları, bölüm kimlikleri, ext2 boyutu ve eski/yeni dosya verileri doğrulandı')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
