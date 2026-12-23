#!/usr/bin/env python3
"""Mevcut GPT imajında hizalı boş alana bir KEMGU veri bölümü ekler."""
import argparse
import os
from pathlib import Path
import shutil
import stat
import struct
import subprocess
import tempfile
import uuid
import zlib

# python3 -c "import uuid;print(uuid.uuid5(uuid.NAMESPACE_DNS,'kemgu.os.h5.partition'))"
TUR = uuid.UUID('9a601ca3-37dd-5890-b72d-64972f96f29d').bytes_le
S = 512
BOS = bytes(16)


def gerekli(ok, neden):
    if not ok:
        raise ValueError(neden)


def oku(f, lba, n=1):
    f.seek(lba*S)
    b = f.read(n*S)
    gerekli(len(b) == n*S, 'kısa okuma')
    return bytearray(b)


def tablo(f, son, yedek):
    yer, diger, bas = (son, 1, son-32) if yedek else (1, son, 2)
    h = oku(f, yer)
    imza, surum, boy, crc, ayr, burasi, karsi, ilk, bit, kim, t, n, gen, tc = struct.unpack_from('<8sIIIIQQQQ16sQIII', h)
    gerekli((imza, surum, boy, ayr, burasi, karsi, t, n, gen) ==
            (b'EFI PART', 65536, 92, 0, yer, diger, bas, 128, 128), 'GPT düzeni')
    gerekli(34 <= ilk <= bit < son-32 and kim != BOS, 'GPT sınırı veya GUID')
    struct.pack_into('<I', h, 16, 0)
    gerekli(zlib.crc32(h[:boy]) == crc, 'GPT başlık CRC')
    b = oku(f, bas, 32)
    gerekli(zlib.crc32(b) == tc, 'GPT tablo CRC')
    return h, (ilk, bit, kim, b)


def plan(f, son, adet):
    m = oku(f, 0)
    gerekli(m[510:] == b'\x55\xaa' and m[450] == 238 and not any(m[462:510])
            and struct.unpack_from('<II', m, 454) == (1, min(son, 0xffffffff)), 'koruyucu MBR')
    ana, a = tablo(f, son, False)
    yedek, y = tablo(f, son, True)
    gerekli(a == y, 'GPT kopyaları farklı')
    ilk, bit, kim, b = a
    dolu, kimler, bos = [], set(), []
    for i in range(0, len(b), 128):
        tur, k, l, r = struct.unpack_from('<16s16sQQ', b, i)
        if tur == BOS:
            if not any(b[i:i+128]):
                bos.append(i)
            continue
        gerekli(tur != TUR and k != BOS and k not in kimler, 'tür veya GUID yineleniyor')
        gerekli(ilk <= l <= r <= bit, 'bölüm sınırı')
        kimler.add(k)
        dolu.append((l, r))
    gerekli(bos and adet >= 36*2048, 'boş girdi veya FAT32 alanı yetersiz')
    bas, once = None, ilk-1
    for l, r in sorted(dolu) + [(bit+1, bit+1)]:
        gerekli(l > once, 'çakışan bölümler')
        aday = (once+2048)//2048*2048
        if bas is None and aday+adet <= l:
            bas = aday
        once = r
    gerekli(bas is not None, 'hizalı boşluk yok')
    k = uuid.uuid4().bytes_le
    son_lba = bas+adet-1
    struct.pack_into('<16s16sQQQ72s', b, bos[0], TUR, k, bas, son_lba, 0, 'KEMGU'.encode('utf-16le'))
    for h in (ana, yedek):
        struct.pack_into('<I', h, 88, zlib.crc32(b))
        struct.pack_into('<I', h, 16, zlib.crc32(h[:92]))
    imza = bytearray(S)
    struct.pack_into('<8s16s16sQQ', imza, 0, b'KEMGU801', kim, k, bas, son_lba)
    struct.pack_into('<I', imza, 508, zlib.crc32(imza[:508]))
    return bas, son_lba, imza, b, ana, yedek


def ekle(yol, mib=36):
    yol = Path(yol)
    once = yol.lstat()
    gerekli(stat.S_ISREG(once.st_mode), 'yalnız normal imaj dosyası')
    gerekli(yol.resolve().is_relative_to(Path('build').resolve()), 'build dışında')
    with os.fdopen(os.open(yol, os.O_RDWR | os.O_NOFOLLOW | os.O_NONBLOCK), 'r+b') as f:
        import fcntl
        fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        st = os.fstat(f.fileno())
        gerekli(stat.S_ISREG(st.st_mode) and os.path.samestat(once, st) and st.st_nlink == 1
                and st.st_size % S == 0, 'imaj değişti, bağlı veya hizasız')
        son = st.st_size//S-1
        bas, bit, imza, b, ana, yedek = plan(f, son, mib*2048)
        with tempfile.TemporaryDirectory(dir='build') as td:
            fat = Path(td)/'veri.fat'
            with fat.open('xb') as t:
                t.truncate((bit-bas)*S)
            subprocess.run(['mkfs.fat', '-g', '1/1', '-F', '32', '-s', '1', '-R', '32', '-n', 'KEMGU', fat], check=True)
            f.seek(bas*S)
            f.write(imza)
            with fat.open('rb') as t:
                shutil.copyfileobj(t, f)
            f.flush()
            os.fsync(f.fileno())
        # Önce yedek. İki kopya eşleşmeden çekirdek yazma izni vermez.
        for konum, yer, h in ((son-32, son, yedek), (2, 1, ana)):
            f.seek(konum*S)
            f.write(b)
            f.seek(yer*S)
            f.write(h)
            f.flush()
            os.fsync(f.fileno())
        gerekli(tablo(f, son, False)[1] == tablo(f, son, True)[1], 'geri okuma')
        return bas, bit


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('imaj', type=Path)
    p.add_argument('--mib', type=int, default=36)
    args = p.parse_args()
    print('KEMGU', *ekle(args.imaj, args.mib))
