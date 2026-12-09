"""Dağıtılacak tanı imajının kopyasını QEMU'da açar."""
import argparse
from pathlib import Path
import re
import shutil
import struct

from acilis_kaydi import icerik
from dalga12_fat import Fat
from dalga12_imaj import DATA, Parti, gpt, mbr
from dalga12_kahin import boot,Console,wait_for,fsck
from donanim_kahin import pci_kumesi
from erken_gop import kare
from surec_imaj import dosyali_fat


def kos(w, imaj):
    w.mkdir(parents=True, exist_ok=True)
    bos = w/'bos.fat'
    dosyali_fat(bos, {})
    nvme, = gpt(w/'tani-nvme.img', [(bos, 0, DATA)])
    sata = mbr(w/'tani-sata.img', bos, 0, 0x98F0D0C2)
    disk=w/'urun.img'
    shutil.copyfile(imaj,disk)
    def bolum(i):
        with disk.open('rb') as f:
            f.seek(1024+i*128);t,g,bas,son=struct.unpack('<16s16sQQ',f.read(48))
        assert any(t) and bas<son
        return Parti(disk,i+1,bas,son-bas+1,g,2)
    esp,veri=bolum(0),bolum(1)
    fat_esp = Fat(esp.read())
    assert icerik(fat_esp,'kemgu/ayar.txt').strip()==b'tani=1'
    (w/'k.elf').write_bytes(icerik(fat_esp,'kemgu/cekirdek.elf'))
    with boot(w,esp,nvme,sata) as (q,p,ser):
        wait_for(p,lambda:ser.exists() and b'TANI ACILIS' in ser.read_bytes(),seconds=30)
        _,rgb=kare(q,w)
        assert rgb.count(bytes.fromhex('182818'))>100
        c=Console(w,q,p,ser)
        assert b'TANI DONANIM KAYDI\n' in ser.read_bytes()
        pci = pci_kumesi(q)
        c.shutdown()
    fat = Fat(veri.read())
    assert b'KABUK_HAZIR' in icerik(fat,'kayit/acilis.txt')
    rapor = icerik(fat,'kayit/donanim.txt')
    assert all(re.search(rb'^' + ad + rb' ', rapor, re.M)
               for ad in (b'CPU', b'ACPI_TABLO', b'PCI', b'USB')), rapor
    gercek = {bdf.decode(): (int(uretici,16), int(aygit,16), int(sinif,16)>>8)
              for bdf,uretici,aygit,sinif in re.findall(
                  rb'^PCI ([\da-f:.]+) (\w{4}):(\w{4}) (\w{6})$',rapor,re.M)}
    assert gercek == pci, (gercek, pci)
    fsck(w,veri,'tani-urun')
    print('TANI_IMAJ OK GOP, kalıcı açılış günlüğü, CPU/PCI/USB/ACPI raporu',flush=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('dizin', type=Path)
    p.add_argument('--imaj', type=Path, default=Path('build/kem_os_usb_tani.img'))
    a = p.parse_args()
    kos(a.dizin.resolve(), a.imaj)
