"""Karşılaştırılabilir ext2 sayaç bulgularını e2fsck ile doğrula."""
import os
from pathlib import Path
import re
import struct
import subprocess
import sys
from uuid import UUID

from boru_kahin import BoruConsole
from dalga12_imaj import FAT_LEN, gpt
from dalga12_kahin import boot
from ext2_meta_kahin import imaj_yap
from surec_imaj import imajlar

LINUX = UUID('0FC63DAF-8483-4772-8E79-3D69D8477DE4')
FARK = re.compile(rb'Free (blocks|inodes) count wrong(?: for group #(\d+))? \((\d+), counted=(\d+)\)')


def bulgu(imaj, kod):
    r = subprocess.run(['e2fsck','-fn',imaj], capture_output=True, env={**os.environ, 'LC_ALL':'C'})
    assert r.returncode == kod, (r.stdout, r.stderr)
    sonuc = {}
    for tur, grup, kayit, bulunan in FARK.findall(r.stdout+r.stderr):
        anahtar = (b'blok' if tur==b'blocks' else b'inode', int(grup or b'-1'))
        sonuc[anahtar] = (int(kayit), int(bulunan))
    return sonuc


def main(w):
    usb, nvme, _ = imajlar(w, {})
    d = w/'ext2'
    d.mkdir()
    temiz = imaj_yap(d)
    assert not bulgu(temiz, 0)
    baytlar = temiz.read_bytes()
    bozuk = w/'bozuk.img'
    veri = bytearray(baytlar)
    for ofs, bicim in [(1024+12,'<I'), (1024+16,'<I'), (2048+12,'<H'), (2048+14,'<H')]:
        once, = struct.unpack_from(bicim, veri, ofs)
        struct.pack_into(bicim, veri, ofs, once+1)
    bozuk.write_bytes(veri)
    farklar = bulgu(bozuk, 4)
    assert set(farklar) == {(tur, grup) for tur in (b'blok', b'inode') for grup in (0, -1)}, farklar
    for imaj in (temiz, bozuk):
        with imaj.open('r+b') as f:
            f.truncate(FAT_LEN*512)
    sata, ikinci = gpt(w/'sata-fsck.img', [(temiz, 0, LINUX), (bozuk, 0, LINUX)])
    with boot(w, usb[0], nvme, sata, ag_aygitlari=('-nic','none')) as (q,p,seri):
        c = BoruConsole(w,q,p,seri)
        c.run('bagla ext2 sata0p1 /mnt/temiz')
        c.run('bagla ext2 sata0p2 /mnt/bozuk')
        c.run('fsck /mnt/temiz', b'FSCK EXT2 sayaclar temiz\n')

        def esit(cikti):
            desen = re.compile(rb'FSCK EXT2 (blok|inode) (-?\d+) (\d+) (\d+)')
            assert cikti.endswith(b'HATA ext2 sayac tutarsizligi\n'), cikti
            assert len(cikti.splitlines()) == len(farklar)+1, cikti
            gercek = {(t,int(g)): (int(a),int(b)) for t,g,a,b in desen.findall(cikti)}
            assert gercek == farklar, (gercek, farklar)

        c.run('fsck /mnt/bozuk', esit)
        c.run('fsck --onar /mnt/bozuk', b'HATA ext2 fsck salt okunur\n')
        c.shutdown()
    with ikinci.disk.open('rb') as f:
        for bolum, beklenen in [(sata,baytlar),(ikinci,veri)]:
            f.seek(bolum.start*512)
            assert f.read(len(beklenen)) == beklenen
    print('FSCK EXT2: dört sayım farkı e2fsck ile eşit, iki bölüm değişmedi')


if __name__ == '__main__':
    main(Path(sys.argv[1]).resolve())
