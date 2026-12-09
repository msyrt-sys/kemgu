"""GPT'nin iki kopyasını sgdisk ve Python zlib ile doğrular."""
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import uuid
import zlib

from boru_kahin import BoruConsole
from dalga12_imaj import DATA, Parti
from dalga12_kahin import boot
from surec_imaj import imajlar

SEKTOR = 512
KAPASITE = 262144
BOLUMLER = [(2048, 65536), (131072, 98304)]


def dogrula(disk):
    tablolar = []
    with disk.open('rb') as f:
        mbr = f.read(SEKTOR)
        assert mbr[510:] == b'\x55\xaa' and mbr[450] == 0xee
        assert struct.unpack_from('<II', mbr, 454) == (1, KAPASITE - 1)
        for lba, digeri in [(1, KAPASITE - 1), (KAPASITE - 1, 1)]:
            f.seek(lba * SEKTOR)
            b = bytearray(f.read(SEKTOR))
            sig, rev, boy, crc = struct.unpack_from('<8sIII', b)
            assert (sig, rev, boy) == (b'EFI PART', 0x10000, 92)
            struct.pack_into('<I', b, 16, 0)
            assert zlib.crc32(b[:boy]) == crc, (lba, crc, zlib.crc32(b[:boy]))
            assert struct.unpack_from('<4Q', b, 24) == (lba, digeri, 34, KAPASITE - 34)
            tablo, n, adim, tablo_crc = struct.unpack_from('<QIII', b, 72)
            assert (tablo, n, adim) == (2 if lba == 1 else KAPASITE - 33, 128, 128)
            f.seek(tablo * SEKTOR)
            g = f.read(n * adim)
            assert zlib.crc32(g) == tablo_crc
            tablolar.append(g)
        assert tablolar[0] == tablolar[1]
        kimlikler = set()
        for j, (bas, adet) in enumerate(BOLUMLER):
            tur, raw, ilk, son = struct.unpack_from('<16s16sQQ', tablolar[0], 128*j)
            kimlik = uuid.UUID(bytes_le=raw)
            assert tur == DATA.bytes_le and (ilk, son) == (bas, bas + adet - 1)
            assert kimlik.version == 4 and kimlik not in kimlikler
            kimlikler.add(kimlik)
        assert not any(tablolar[0][128*len(BOLUMLER):])
    if sgdisk := shutil.which('sgdisk'):
        rapor = subprocess.check_output([sgdisk, '-p', '-v', disk], text=True)
        assert 'No problems found.' in rapor, rapor
        for i, (bas, adet) in enumerate(BOLUMLER, start=1):
            assert re.search(rf'^\s*{i}\s+{bas}\s+{bas + adet - 1}\s', rapor, re.M), rapor


def kos(w):
    u, _, s = imajlar(w, {})
    disk = w / 'bos-nvme.img'
    with disk.open('wb') as f:
        f.truncate(KAPASITE * SEKTOR)
    n = Parti(disk, 0, 0, KAPASITE, b'', 0)
    with boot(w, u[0], n, s, ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)
        c.run('bolumle listele nvme0', b'HATA GPT bulunamadi\n')
        c.run('bolumle olustur usb0 2048 4096', b'HATA GPT aygiti bagli\n')
        c.run('bolumle olustur nvme0 2048 4096 4096 4096', b'HATA cakisan bolumler\n')
        c.run('bolumle olustur nvme0 2048 65536 131072 98304')
        dogrula(disk)
        c.run('bolumle listele nvme0', b'GPT 1 2048 65536\nGPT 2 131072 98304\n')
        c.run('bolumle olustur nvme0 2048 4096', b'HATA GPT tablo alani bos degil\n')
    dogrula(disk)
    with disk.open('r+b') as f:
        f.seek((KAPASITE - 1) * SEKTOR + 16)
        bak = f.read(1)
        f.seek(-1, 1)
        f.write(bytes([bak[0] ^ 1]))
    with boot(w, u[0], n, s, ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)
        c.run('bolumle listele nvme0', b'HATA GPT yedek baslik CRC\n')
    print('GPT birincil ve yedek başlık, girdi CRC ve hata şekilleri doğrulandı')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
