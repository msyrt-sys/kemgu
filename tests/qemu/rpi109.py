"""Pi 4 için yalnız build altında iki FAT32 imajı oluştur ve geri oku."""
import argparse
from pathlib import Path
import re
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
    subprocess.run(['mkfs.fat', '-F', '32', '-h', str(BAS), str(fat)], check=True)
    kaynaklar = {ad: imaj.parent/ad for ad in ('config.txt', 'kernel8.img')}
    if firmware:
        kaynaklar.update({ad: firmware/ad for ad in DONANIM})
        subprocess.run(['mmd', '-i', fat, '::/overlays'], check=True)
    for ad, yol in kaynaklar.items():
        if not yol.is_file() or not yol.stat().st_size or not yol.resolve().is_relative_to(Path('build').resolve()):
            raise ValueError(yol)
        subprocess.run(['mcopy', '-i', fat, yol, '::/'+ad], check=True)
    with disk.open('xb') as f, fat.open('rb') as g:
        f.write(kayit())
        f.seek(BAS*512)
        shutil.copyfileobj(g, f)
        f.truncate(128*1024*1024)
    for ad, yol in kaynaklar.items():
        if subprocess.check_output(['mtype', '-i', f'{disk}@@{BAS*512}', '::/'+ad]) != yol.read_bytes():
            raise ValueError('SD geri okuma farklı '+ad)
    return disk


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--paket', action='store_true')
    a = p.parse_args()
    araclar = ['llvm-objdump', 'mkfs.fat', 'mcopy', 'mtype', 'mmd']
    if not a.paket:
        araclar.append('qemu-system-aarch64')
    eksik = [ad for ad in araclar if not shutil.which(ad)]
    if eksik:
        if a.paket:
            p.error(str(eksik))
        print('ATLANDI Pi 4', *eksik)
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
            print('Pi 4 FAT32 ürün ve deney OK. ATLANDI raspi4b modeli yok')


if __name__ == '__main__':
    main()
