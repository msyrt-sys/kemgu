"""QEMU'da son FAT32 kümesinin kullanımı, ENOSPC ve silme sonrası yeniden yazma."""

from pathlib import Path
import struct
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'qemu'))

from dalga12_fat import Fat
from dalga12_imaj import Parti
from dalga12_kahin import boot, fsck
from fat_yazici import MERHABA, hazirla
from surec_imaj import imajlar
from surec_kahin import SurecConsole


def hazir(w):
    yol = w / 'doluluk.img'
    hazirla(yol, gpt=True)  # 64 MiB ve bir küme başına bir sektör
    with yol.open('rb') as f:
        f.seek(2*512+16)
        kimlik, bas, bitis = struct.unpack('<16sQQ', f.read(32))
    nvme = Parti(yol, 1, bas, bitis-bas+1, kimlik, 2)
    veri = bytearray(nvme.read())
    fat = Fat(veri)
    assert len(veri) == 64 * 1024**2 and len(fat.fat) // 512 > 256
    ayr, = struct.unpack_from('<H', veri, 14)
    ilk, son = 9, fat.count+1
    for k in range(ilk, son):
        for taban in (ayr*512, ayr*512+len(fat.fat)):
            struct.pack_into('<I', veri, taban+k*4, k+1 if k+1 < son else 0xfffffff)
    kok = (fat.first + (fat.root-2)*fat.spc)*512
    while veri[kok]:
        kok += 32
    veri[kok:kok+12] = b'DOLGU   BIN\x20'
    struct.pack_into('<HHI', veri, kok+24, 0x5c21, ilk, (son-ilk)*fat.spc*512)
    for bilgi in (fat.info, fat.info+fat.backup):
        struct.pack_into('<II', veri, bilgi*512+488, 1, son)
    with yol.open('r+b') as f:
        f.seek(bas*512)
        f.write(veri)
    return nvme


def kos(w):
    usb, _, sata = imajlar(w, {})
    nvme = hazir(w)
    fsck(w, nvme, 'doluluk-taban')
    with boot(w, usb[0], nvme, sata, ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = SurecConsole(w, q, p, seri)
        c.run('bagla --yazilabilir nvme0p1')
        c.run('cd /diskler/nvme0p1')
        c.run('yaz son.txt a')
        c.run('yaz tasan.txt b', b'HATA disk dolu\n')
        c.run('cat son.txt', b'a\n')
        c.run('sil son.txt')
        c.run('yaz geri.txt yeniden')
        c.run('sync')
        c.shutdown()
    fsck(w, nvme, 'doluluk-son')
    fat = Fat(nvme.read())
    fat.verify_info()
    adlar = {ad.lower(): ad for ad in fat.directory(fat.root)}
    assert 'son.txt' not in adlar and 'tasan.txt' not in adlar, adlar
    assert fat.get('/' + adlar['geri.txt']) == b'yeniden'
    assert fat.get('/merhaba.txt') == MERHABA
    assert not struct.unpack_from('<I', fat.data, fat.info*512+488)[0]
    print('FAT32 son küme, ENOSPC, silme sonrası yazma ve fsck doğrulandı')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
