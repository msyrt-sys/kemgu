"""df ve du sayıları için bağlanmamış FAT32/ext2/ext4 disklerini ölçer."""
from pathlib import Path
import re
import struct
import subprocess
import sys

from ag_arac_kahin import komut
from boru_kahin import BoruConsole
from dalga12_fat import Fat
from dalga12_imaj import DATA, gpt
from dalga12_kahin import boot
from surec_imaj import imajlar


def arac(*args):
    return subprocess.check_output(args, stderr=subprocess.DEVNULL, text=True)


def ext(w, tur):
    kok = w / tur
    (kok / 'dal' / 'alt').mkdir(parents=True)
    (kok / 'dal' / 'alt' / 'dosya').write_bytes(b'x' * 2001)
    (kok / 'dal' / 'ayni').hardlink_to(kok / 'dal' / 'alt' / 'dosya')
    with (kok / 'dal' / 'seyrek').open('wb') as f:
        f.seek(8096)
        f.write(b'dalga29')
    (kok / 'dal' / 'bos').touch()
    imaj = w / f'{tur}.img'
    with imaj.open('wb') as f:
        f.truncate(64 * 1024 ** 2)
    subprocess.run(['mke2fs', '-q', '-F', '-t', tur, '-b', '1024',
                    '-O', '^dir_index', '-d', str(kok), str(imaj)], check=True)
    rapor = arac('dumpe2fs', '-h', imaj)
    def saya(ad):
        return int(re.search(rf'^{ad}:\s+(\d+)', rapor, re.M).group(1))
    toplam, bos, blok = (saya(ad) for ad in ('Block count', 'Free blocks', 'Block size'))
    inode = {}
    for yol in ('/dal', '/dal/alt', '/dal/alt/dosya', '/dal/ayni', '/dal/seyrek', '/dal/bos'):
        stat = arac('debugfs', '-R', f'stat {yol}', imaj)
        no = int(re.search(r'Inode: (\d+)', stat).group(1))
        inode[no] = int(re.search(r'Blockcount: (\d+)', stat).group(1))
    assert len(inode) == 5
    return imaj, (toplam, toplam-bos, bos, blok), sum(inode.values()) * 512


def fat_say(ham):
    f = Fat(ham)
    f.verify_info()
    bos = sum((i[0] & 0x0fffffff) == 0 for i in
              struct.iter_unpack('<I', f.fat[8:(f.count+2)*4]))
    k, _, _ = f.directory(f.root)['VERI']
    ayri = len(f.chain(k))
    for ad, (ilk, boy, dizin) in f.directory(k).items():
        if ad not in ('.', '..') and ilk:
            assert boy and not dizin
            ayri += len(f.chain(ilk))
    return (f.count, f.count-bos, bos, f.spc*512), ayri


def denetle(yol, df, du, df_cikti, du_cikti, tur=None):
    df_satir = 'DF ' + (tur+' ' if tur else '') + yol
    bek = (df_satir + ' ' + ' '.join(map(str, df)) + '\n').encode()
    assert bek in df_cikti, (yol, bek, df_cikti)
    hedef = yol + ('/dal' if tur else '/veri')
    bek = f'{du}\t{hedef}\n'.encode()
    assert bek in du_cikti, (bek, du_cikti)


def kos(w):
    usb, _, _ = imajlar(w, {}, dosyalar={'veri.bin': b'abcdef' * 300, 'bos': b''})
    e2, df2, du2 = ext(w, 'ext2')
    e4, df4, du4 = ext(w, 'ext4')
    sata, = gpt(w / 'sata-ext2.img', [(e2, 0, DATA)])
    nvme, = gpt(w / 'nvme-ext4.img', [(e4, 0, DATA)])
    with boot(w, usb[0], nvme, sata, ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)
        komut(c, 'bagla ext2 sata0p1 /mnt/iki')
        komut(c, 'bagla ext4 nvme0p1 /mnt/dort')
        olcum = {}
        for yol, df, du in [
            ('/diskler/usb0p2', 'df /diskler/usb0p2', 'du /diskler/usb0p2/veri'),
            ('/mnt/iki', 'df /mnt/iki', 'du /mnt/iki/dal'),
            ('/mnt/dort', 'df /mnt/dort', 'du /mnt/dort/dal'),
        ]:
            olcum[yol] = komut(c, df), komut(c, du)
        komut(c, 'sync')
    fat_df, fat_du = fat_say(usb[1].read())
    denetle('/diskler/usb0p2', fat_df, fat_du, *olcum['/diskler/usb0p2'])
    denetle('/mnt/iki', df2, du2, *olcum['/mnt/iki'], 'ext2')
    denetle('/mnt/dort', df4, du4, *olcum['/mnt/dort'], 'ext4')
    print(f'FAT32, ext2 ve ext4 df/du disklerle aynı, ayrılan bayt {fat_du}/{du2}/{du4}')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
