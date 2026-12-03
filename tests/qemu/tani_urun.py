"""Dağıtılacak tanı imajının kopyasını QEMU'da açar."""
from pathlib import Path
import shutil
import struct
import sys
from acilis_kaydi import icerik
from dalga12_fat import Fat
from dalga12_imaj import Parti,images
from dalga12_kahin import boot,Console,wait_for,fsck
from erken_gop import kare


def kos(w):
    _,nvme,sata=images(w,'gpt')
    disk=w/'urun.img'
    shutil.copyfile('build/kem_os_usb_tani.img',disk)
    def bolum(i):
        with disk.open('rb') as f:
            f.seek(1024+i*128);t,g,bas,son=struct.unpack('<16s16sQQ',f.read(48))
        assert any(t) and bas<son
        return Parti(disk,i+1,bas,son-bas+1,g,2)
    esp,veri=bolum(0),bolum(1)
    assert icerik(Fat(esp.read()),'kemgu/ayar.txt').strip()==b'tani=1'
    with boot(w,esp,nvme,sata) as (q,p,ser):
        wait_for(p,lambda:ser.exists() and b'TANI ACILIS' in ser.read_bytes(),seconds=30)
        _,rgb=kare(q,w)
        assert rgb.count(bytes.fromhex('182818'))>100
        c=Console(w,q,p,ser)
        c.shutdown()
    assert b'KABUK_HAZIR' in icerik(Fat(veri.read()),'kayit/acilis.txt')
    fsck(w,veri,'tani-urun')
    print('TANI_IMAJ OK komut satırı, GOP pikseli ve kalıcı açılış günlüğü',flush=True)


if __name__=='__main__':kos(Path(sys.argv[1]).resolve())
