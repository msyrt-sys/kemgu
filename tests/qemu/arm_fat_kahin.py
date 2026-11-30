"""ARM FAT32 üzerinde iki yönlü, çok kümeli dosya aktarımı."""
from pathlib import Path
import shutil
import subprocess
import struct
from dalga12_fat import Fat
from dalga12_imaj import DATA, gpt
from surec_imaj import dosyali_fat

from arm_blok_kahin import baslat, disk_yap, host_liste
from arm_deney_derle import deney_derle
from calisma_dizini import calisma_dizini
from qemu_arm import hizlandirici


def host_fat(disk,lba):
    with disk.open('rb') as f:
        f.seek(lba*512+32)
        sektor,=struct.unpack('<I',f.read(4))
        f.seek(lba*512)
        return Fat(f.read(sektor*512))


def mcopy(disk, lba, src, dst):
    if shutil.which('mcopy'):
        subprocess.run(['mcopy', '-o', '-i', f'{disk}@@{lba*512}', src, dst], check=True)
    else:
        assert isinstance(src,str) and src.startswith('::')
        Path(dst).write_bytes(host_fat(disk,lba).get(src[2:]))


def dene(w, imaj, hiz):
    veri=bytes((i*29+7)&255 for i in range(8193))
    if shutil.which('mcopy'):
        disk=disk_yap(w,'gpt')
        lba=host_liste(disk)[0][1]
        girdi=w/'host.bin'
        girdi.write_bytes(veri)
        subprocess.run(['mmd','-i',f'{disk}@@{lba*512}','::GIRDI'],check=True)
        mcopy(disk,lba,girdi,'::GIRDI/HOST.BIN')
        arac='mtools'
    else:
        bolum=w/'bolum.fat'
        dosyali_fat(bolum,{'GIRDI':{'HOST.BIN':veri}})
        disk=w/'gpt.img'
        gpt(disk,[(bolum,0,DATA)])
        lba=host_liste(disk)[0][1]
        arac='Python FAT32'
    seri=baslat(imaj,disk,w/'seri',r'ARM FAT (?:YAZILDI|HATA)',hiz)
    assert b'ARM FAT YAZILDI' in seri, seri[-400:]
    cikti=w/'geri.bin'
    mcopy(disk,lba,'::KONUK.BIN',cikti)
    assert cikti.read_bytes()==bytes(v^85 for v in veri)
    print(f'{hiz} {arac} → ARM VFS → {arac}, {len(veri)} bayt eşit')


if __name__=='__main__':
    with calisma_dizini(prefix='arm-fat-derle-') as td:
        imaj=deney_derle(Path(td),'arm_fat_konuk.kem')
        for hiz in ['tcg']+(['kvm'] if hizlandirici()=='kvm' else []):
            with calisma_dizini(prefix='arm-fat-') as w:
                dene(Path(w),imaj,hiz)
