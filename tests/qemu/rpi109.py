"""Pi 4 için yalnız build altında iki FAT32 imajı oluştur ve geri oku."""
import argparse
from pathlib import Path
import re
import struct
from dalga12_fat import Fat
from surec_imaj import dosyali_fat
import shutil
import subprocess
from tempfile import TemporaryDirectory

from rpi_kuyruk import calistir, uret
from rpi_sd import BAS, BOY, kayit

DONANIM = ('start4.elf', 'fixup4.dat', 'bcm2711-rpi-4-b.dtb', 'overlays/disable-bt.dtbo')


def hazirla(w, imaj, firmware):
    fat = w/'pi.fat'
    disk = w/'sd.img'
    with fat.open('xb') as f:
        f.truncate(BOY*512)
    subprocess.run(['mkfs.fat', '-F', '32', '-s', '1', '-h', str(BAS), str(fat)], check=True)
    kaynaklar = {ad: imaj.parent/ad for ad in ('config.txt', 'kernel8.img')}
    if firmware:
        kaynaklar.update({ad: firmware/ad for ad in DONANIM})
    dosyalar = {'': {}}
    for ad, yol in kaynaklar.items():
        if not yol.is_file() or not yol.stat().st_size or not yol.resolve().is_relative_to(Path('build').resolve()):
            raise ValueError(yol)
        dizin, _, isim = ad.rpartition('/')
        dosyalar.setdefault(dizin, {})[isim] = yol.read_bytes()
    dosyali_fat(fat, dosyalar, bos_taban=bytearray(fat.read_bytes()))
    subprocess.run(['fsck.fat', '-n', fat], check=True)
    with disk.open('xb') as f, fat.open('rb') as g:
        f.write(kayit())
        f.seek(BAS*512)
        shutil.copyfileobj(g, f)
        f.truncate(128*1024*1024)
    with disk.open('rb') as f:
        mbr = f.read(512)
        assert mbr[510:] == b'\x55\xaa' and struct.unpack_from('<II', mbr, 454) == (BAS, BOY)
        f.seek(BAS*512)
        geri = Fat(f.read(BOY*512))
    geri.verify_info()
    for ad, yol in kaynaklar.items():
        if geri.get('/'+ad.replace('overlays/', 'OVERLAYS/')) != yol.read_bytes():
            raise ValueError('SD geri okuma farklı '+ad)
    return disk


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--paket', action='store_true')
    a = p.parse_args()
    araclar = ['llvm-objdump', 'mkfs.fat', 'fsck.fat']
    if not a.paket:
        araclar.append('qemu-system-aarch64')
    eksik = [ad for ad in araclar if not shutil.which(ad)]
    if eksik:
        if a.paket:
            p.error(str(eksik))
        print(f"ATLANDI ({', '.join(eksik)} yok): Pi 4")
        return
    with TemporaryDirectory(dir='build', prefix='pi109-') as td:
        w = Path(td).resolve()
        hedef = w/'paket'
        hedef.mkdir()
        imajlar = uret(w, hedef)
        firmware = Path('build/pi4-firmware') if a.paket else None
        if firmware and not firmware.exists():
            print('Yalnız KEMGU içeriği. Kart için eksik', *DONANIM)
            firmware = None
        kart = False
        if not a.paket:
            modeller = subprocess.check_output(['qemu-system-aarch64', '-machine', 'help'], text=True)
            kart = bool(re.search(r'^raspi4b\s', modeller, re.M))
        for deney, imaj in enumerate(imajlar):
            ad = imaj.parent.name
            d = w/ad
            disk = hazirla(d, imaj, firmware)
            if a.paket:
                cikti = Path('build')/('pi4-'+ad+'.img')
                disk.replace(cikti)
                print(cikti, 'FAT32 geri okuma OK')
            elif kart:
                calistir(d, imaj, bool(deney), kart=4,
                         ek=('-drive', f'if=sd,file={disk},format=raw,snapshot=on'))
                print((d/'seri').read_text(encoding='utf-8'))
        if not a.paket and not kart:
            print('Pi 4 FAT32 ürün ve deney OK')
            print('ATLANDI (raspi4b modeli yok): Pi 4 sanal açılışı')


if __name__ == '__main__':
    main()
