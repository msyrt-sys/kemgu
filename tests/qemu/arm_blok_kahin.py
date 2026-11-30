"""Virtio-blk üstünde ARM bölüm listesini bağımsız disk araçlarıyla karşılaştırır."""
import json
import re
import shutil
import struct
import subprocess
import sys
from pathlib import Path

from calisma_dizini import calisma_dizini
from dalga12_imaj import DATA, FAT_LEN, gpt, mbr
from fat_yazici import hazirla

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tools'))
from qemu_arm import hizlandirici, kos


def disk_yap(w, tur):
    yol = w/(tur+'.img')
    arac = shutil.which('sgdisk' if tur == 'gpt' else 'sfdisk')
    if arac and shutil.which('mkfs.fat'):
        with yol.open('wb') as f:
            f.truncate(96*1024**2)
        if tur == 'gpt':
            subprocess.run([arac, '--clear', '--new=1:2048:+64M', '--typecode=1:0700',
                            '--new=2:0:+4M', '--typecode=2:8300', yol], check=True, capture_output=True)
        else:
            subprocess.run([arac, yol], input=b'label: dos\n2048,131072,c\n133120,8192,83\n',
                           check=True, capture_output=True)
        subprocess.run(['mkfs.fat', '-F', '32', '--offset=2048', yol, str(FAT_LEN//2)],
                       check=True, capture_output=True)
    else:
        kaynak = w/'bolum.fat'
        hazirla(kaynak)
        if tur == 'gpt':
            gpt(yol, [(kaynak, 0, DATA)])
        else:
            mbr(yol, kaynak, 0, 0x2046)
    return yol


def host_liste(yol):
    if shutil.which('sfdisk'):
        v = subprocess.check_output(['sfdisk', '--json', yol], text=True)
        return [(i, p['start'], p['size']) for i, p in
                enumerate(json.loads(v)['partitiontable']['partitions'], 1)]
    with yol.open('rb') as f:
        sec = f.read(512)
        if sec[450] != 0xee:
            return [(i+1, *struct.unpack_from('<II', sec, 454+i*16)) for i in range(4) if sec[450+i*16]]
        hdr = f.read(512)
        assert hdr[:8] == b'EFI PART'
        lba, n, boy = struct.unpack_from('<QII', hdr, 72)
        f.seek(lba*512)
        don = []
        for i in range(n):
            girdi = f.read(boy)
            if any(girdi[:16]):
                a, b = struct.unpack_from('<QQ', girdi, 32)
                don.append((i+1, a, b-a+1))
        return don


def baslat(imaj, disk, seri, son, hiz, n=1):
    kos(['-smp',str(n),'-display','none','-global','virtio-mmio.force-legacy=false',
         '-drive',f'file={disk},format=raw,if=none,id=d0','-device','virtio-blk-device,drive=d0',
         '-kernel',str(imaj)], seri, son, 15, hiz=hiz)
    return seri.read_bytes()


def olc(w, imaj, hiz):
    for tur in ('mbr','gpt'):
        disk = disk_yap(w, tur)
        beklenen = host_liste(disk)
        with disk.open('rb') as f:
            once = f.read(34*512)
        cikti = baslat(imaj, disk, w/(tur+'.out'), r'ARM BOLUM SON', hiz)
        bulan = [tuple(int(x,16) for x in s) for s in re.findall(
            rb'^ARM BOLUM ([0-9a-f]+) ([0-9a-f]+) ([0-9a-f]+)\r?$', cikti,re.M)]
        assert bulan == beklenen and bulan, (bulan,beklenen)
        with disk.open('rb') as f:
            assert f.read(len(once)) == once
        print(f'{hiz} {tur} konuk/host={bulan}',flush=True)
    # Yalnız birincil başlığın kayıtlı sağlama toplamı değişir.
    with disk.open('r+b') as f:
        f.seek(512+16)
        ilk = f.read(1)[0]
        f.seek(512+16)
        f.write(bytes([ilk^1]))
    veri = baslat(imaj, disk, w/'crc.out', r'ARM BOLUM (?:HATA .*|SON)', hiz)
    assert b'ARM BOLUM HATA GPT baslik CRC' in veri.splitlines() and b'ARM BOLUM SON' not in veri, veri[-400:]
    print(f'{hiz} GPT başlık CRC hatası reddedildi',flush=True)


if __name__ == '__main__':
    for hiz in ['tcg']+(['kvm'] if hizlandirici() == 'kvm' else []):
        with calisma_dizini(prefix='arm-blok-') as td:
            olc(Path(td), Path('build/kem_os.img').resolve(), hiz)
