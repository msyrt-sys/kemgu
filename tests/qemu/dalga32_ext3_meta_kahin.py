"""Klasik JBD metadata yazımını bağımsız e2fsprogs ve ham bloklarla sınar."""

from pathlib import Path
import os
import re
import struct
import subprocess
import sys

from boru_kahin import BoruConsole
from dalga12_imaj import DATA, FAT_LEN, gpt
from dalga12_kahin import boot
from dalga32_ext3_kahin import debug
from surec_imaj import imajlar


VERI = b'ext3 veri bloku korunur\n'
IMZA = 0xc03b3998


def blok(imaj, boy, sira):
    with imaj.open('rb') as f:
        f.seek(sira * boy)
        return f.read(boy)


def nitelik(imaj, kip, uid, gid):
    stat = debug(imaj, '-R', 'stat /dosya.txt')
    assert int(re.search(rb'Mode:\s+([0-7]+)', stat)[1], 8) == kip, stat
    assert tuple(map(int, re.search(rb'User:\s+(\d+)\s+Group:\s+(\d+)', stat).groups())) == (uid, gid), stat
    assert debug(imaj, '-R', 'cat /dosya.txt') == VERI


def fikstur(w, boy):
    imaj = w / f'temiz-{boy}.ext3'
    subprocess.run(['mke2fs', '-q', '-F', '-t', 'ext3', '-b', str(boy),
                    imaj, str(FAT_LEN * 512 // boy)], check=True)
    kaynak = w / 'dosya.txt'
    kaynak.write_bytes(VERI)
    debug(imaj, '-w', '-R', f'write {kaynak} /dosya.txt')
    debug(imaj, '-w', '-R', 'set_inode_field /dosya.txt mode 0100644')
    nitelik(imaj, 0o644, 0, 0)
    yer = debug(imaj, '-R', 'imap /dosya.txt')
    hedef = int(re.search(rb'located at block (\d+)', yer)[1])
    gunluk = [int(debug(imaj, '-R', f'bmap <8> {i}')) for i in range(4)]
    sira, bas = struct.unpack_from('>II', blok(imaj, boy, gunluk[0]), 24)
    assert bas == 0 and hedef not in gunluk and len(set(gunluk)) == 4
    return imaj, hedef, gunluk, sira


def tutarli(imaj):
    kontrol = subprocess.run(['e2fsck', '-fn', imaj], check=True, capture_output=True)
    assert b'Fix?' not in kontrol.stdout and b'skipping journal recovery' not in kontrol.stderr


def dogrula(imaj, boy, hedef, gunluk, sira, kesinti):
    fs = blok(imaj, 1024, 1)
    gerektirir = bool(struct.unpack_from('<I', fs, 96)[0] & 4)
    sira_yeni, bas = struct.unpack_from('>II', blok(imaj, boy, gunluk[0]), 24)
    assert (gerektirir, sira_yeni, bas) == ((True, sira, 1) if kesinti else (False, sira + 2, 0))
    islem = sira if kesinti else sira + 1
    tanim = struct.unpack_from('>5I', blok(imaj, boy, gunluk[1]))
    assert tanim == (IMZA, 1, islem, hedef, 8), tanim
    kesin = struct.unpack_from('>3I', blok(imaj, boy, gunluk[3]))
    assert kesin == ((0, 0, 0) if kesinti == 'once' else (IMZA, 2, islem)), kesin
    if kesinti:
        nitelik(imaj, 0o644, 0, 0)
        debug(imaj, '-w', '-R', 'journal_run')
        nitelik(imaj, 0o640 if kesinti == 'sonra' else 0o644, 0, 0)
    else:
        nitelik(imaj, 0o640, 1000, 42)
        assert blok(imaj, boy, hedef) == blok(imaj, boy, gunluk[2])
    tutarli(imaj)
    print(f'EXT3 META OK blok={boy} sira={sira}->{sira_yeni} hedef={hedef} kesinti={kesinti or "yok"}')


def kos(w):
    kesinti = os.getenv('D32_EXT3_KESINTI', '')
    assert kesinti in ('', 'once', 'sonra')
    boylar = (1024,) if kesinti else (1024, 4096)
    fiksturler = [fikstur(w.resolve(), boy) for boy in boylar]
    usb, _, sata = imajlar(w, {})
    parcalar = gpt(w / 'meta-nvme.img', [(f[0], 0, DATA) for f in fiksturler]+[(fiksturler[0][0], 0, DATA)])
    with boot(w, usb[0], parcalar[0], sata, ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)
        salt = f'nvme0p{len(boylar)+1}'
        c.run(f'bagla ext3 {salt} /mnt/salt')
        c.run('kip 640 /mnt/salt/dosya.txt', b'HATA ext2 salt okunur\n')
        c.run(f'bagla ext3-meta {salt} /mnt/engel', b'HATA ext2 bolum zaten bagli\n')
        komutlar = [
            ('bagla ext3-meta nvme0p1 /mnt/meta', 'yaz /mnt/meta/dosya.txt degisti',
             'kip 640 /mnt/meta/dosya.txt', 'sahiplik 1000:42 /mnt/meta/dosya.txt',
             'cat /mnt/meta/dosya.txt'),
            ('bagla ext3-meta nvme0p2 /mnt/meta4k', 'yaz /mnt/meta4k/dosya.txt degisti',
             'kip 640 /mnt/meta4k/dosya.txt', 'sahiplik 1000:42 /mnt/meta4k/dosya.txt',
             'cat /mnt/meta4k/dosya.txt'),
        ]
        for i, (bagla, yaz, kip, sahip, oku) in enumerate(komutlar[:len(boylar)], 1):
            c.run(bagla)
            c.run(f'bagla ext3 nvme0p{i} /mnt/engel', b'HATA ext2 bolum zaten bagli\n')
            c.run(yaz, b'HATA ext2 salt okunur\n')
            c.run(kip, b'HATA ext3 olcum kesintisi\n' if kesinti else b'')
            if kesinti:
                q.call('quit')
                break
            c.run(sahip)
            c.run(oku, VERI)
        if not kesinti:
            c.shutdown()
    for boy, parca, (_, hedef, gunluk, sira) in zip(boylar, parcalar, fiksturler):
        cikan = w / f'son-{boy}.ext3'
        cikan.write_bytes(parca.read())
        dogrula(cikan, boy, hedef, gunluk, sira, kesinti)


if __name__ == '__main__':
    kos(Path(sys.argv[1]))
