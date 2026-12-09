"""Python'un ürettiği ve fsck.fat'in doğruladığı FAT12/16 imajları."""
from pathlib import Path
import struct
import subprocess
import sys
from types import SimpleNamespace

from ag_arac_kahin import komut
from boru_kahin import BoruConsole
from dalga12_kahin import boot
from surec_imaj import imajlar


def girdisi(ad, tur, kume, boy=0):
    b = bytearray(32)
    b[:11] = ad
    b[11] = tur
    struct.pack_into('<HHHI', b, 22, 0, (2026 - 1980) * 512 + 12 * 32 + 9, kume, boy)
    return b


def uret(yol, bit):
    sec, birim, kok, fat = (2880, 1, 224, 9) if bit == 12 else (16384, 2, 512, 32)
    medya = 0xf0 if bit == 12 else 0xf8
    b = bytearray(sec * 512)
    b[:11] = b'\xeb\x3c\x90KEMGU   '
    struct.pack_into('<HBHBHHBHHHII', b, 11, 512, birim, 1, 2, kok, sec, medya, fat, 18, 2, 0, 0)
    b[38:62] = b'\x29' + struct.pack('<I', bit) + b'NO NAME    ' + f'FAT{bit}   '.encode()
    b[510:512] = b'\x55\xaa'
    tablo = bytearray(fat * 512)

    def zincir(k, deger):
        if bit == 16:
            struct.pack_into('<H', tablo, k * 2, deger)
        else:
            o = k + k // 2
            v = struct.unpack_from('<H', tablo, o)[0]
            v = ((v & 0xf) | deger << 4) if k % 2 else ((v & 0xf000) | deger)
            struct.pack_into('<H', tablo, o, v)

    son = (1 << bit) - 1
    zincir(0, (son & ~255) | medya)
    zincir(1, son)
    zincir(2, son)
    # 341 numaralı FAT12 girdisinin on iki biti iki sektörün ortasındadır.
    k1, k2 = (341, 342) if bit == 12 else (409, 819)
    zincir(k1, k2)
    zincir(k2, son)
    veri = f'FAT{bit} isaret\n'.encode() * (54 if bit == 12 else 100)
    bas = (1 + 2 * fat) * 512
    b[512:512 + len(tablo)] = tablo
    b[512 + len(tablo):bas] = tablo
    b[bas:bas + 32] = girdisi(b'ALT        ', 16, 2)
    data = bas + kok * 32
    b[data:data + 32] = girdisi(b'.          ', 16, 2)
    b[data + 32:data + 64] = girdisi(b'..         ', 16, 0)
    b[data + 64:data + 96] = girdisi(b'AD      TXT', 32, k1, len(veri))
    limit = 512 * birim
    for k, ham in ((k1, veri[:limit]), (k2, veri[limit:])):
        o = data + (k - 2) * limit
        b[o:o + len(ham)] = ham
    yol.write_bytes(b)
    chk = subprocess.run(['fsck.fat', '-n', yol], capture_output=True, text=True)
    assert chk.returncode == 0, chk.stdout + chk.stderr
    return veri


def kos(w):
    fat12, fat16 = (w / f'fat{bit}.img' for bit in (12, 16))
    a, b = uret(fat12, 12), uret(fat16, 16)
    usb, _, sata = imajlar(w, {})
    bolumlu = w / 'fat16-nvme.img'
    mbr = bytearray(512)
    mbr[450] = 6
    struct.pack_into('<II', mbr, 454, 2048, fat16.stat().st_size // 512)
    mbr[510:512] = b'\x55\xaa'
    with bolumlu.open('wb') as f:
        f.write(mbr)
        f.seek(2048 * 512)
        f.write(fat16.read_bytes())
    nvme = SimpleNamespace(disk=bolumlu)
    with boot(w, usb[0], nvme, sata, usb2=SimpleNamespace(disk=fat12), ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)
        c.run('bagla fat sata0 /mnt/no', b'HATA FAT12/16 BPB\n')
        for bagla, bit, veri in (('bagla fat usb1 /mnt/fat12', 12, a), ('bagla fat nvme0p1 /mnt/fat16', 16, b)):
            c.run(bagla, f'FAT BAGLI /mnt/fat{bit} {bit}\n'.encode())
            assert b'AD.TXT\n' in komut(c, f'ls /mnt/fat{bit}/alt')
            c.expected = c.output()
            c.run(f'cat /mnt/fat{bit}/alt/ad.txt', veri)
            c.run(f'yaz /mnt/fat{bit}/alt/ad.txt degis', b'HATA bolum salt okunur\n')
    print('FAT12 disket imajı ve FAT16 küçük bölüm, fsck.fat ve QEMU ile doğrulandı')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
