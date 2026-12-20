"""Salt okunur VirtIO kaynağında ARM RAM yazıları yalnız oturum boyunca kalır."""
from hashlib import file_digest
from pathlib import Path
import sys

from qemu66 import arm, kabuk, derle, calisma_dizini
from dalga12_imaj import DATA, gpt
from surec_imaj import dosyali_fat

sys.path.insert(0, 'tools/g6')
from ramdisk import olustur
from gizli_ramdisk import hazirla


def dene(w, imaj):
    dosyali_fat(w/'kok.fat', {})
    a, _ = hazirla(w/'cift', 1)
    (w/'ram.fat').write_bytes(olustur(a.parent, arm=True))
    disk = w/'arm.img'
    gpt(disk, [(w/'kok.fat', 0, DATA), (w/'ram.fat', 0, DATA)])
    with disk.open('rb') as f:
        once = file_digest(f, 'sha256').digest()
    cmd = arm(imaj, disk, 'max')
    cmd[cmd.index('-drive')+1] += ',readonly=on'
    cmd += ['-netdev', 'user,id=n,restrict=on', '-device', 'virtio-net-device,netdev=n']
    for i in range(2):
        with kabuk(w, f'arm{i}', cmd, b'kemgu> ') as k:
            k('ag ayarla 10.0.2.15/24 10.0.2.2', 'AG AYAR OK')
            k('gizli kok /ram/gizli', 'GIZLI kok /ram/gizli gecici')
            k('gizli sec otp a', 'RED defter yeniden kullanimi')
            k('gizli sec psk b', 'GIZLI secildi psk b')
            k('cat /ram/son.txt', 'bulunamadi')
            k('yaz /ram/son.txt ucucu', 'kemgu> ')
            k('cat /ram/son.txt', 'ucucu')
            k('gizli kok usb', 'kalici')
    with disk.open('rb') as f:
        assert file_digest(f, 'sha256').digest() == once
    print('ARM RAM yeniden açılış ve kaynak özeti OK')


if __name__ == '__main__':
    with calisma_dizini(prefix='arm73-') as tmp:
        w = Path(tmp)
        derleyici = Path(sys.argv[1])
        dene(w, derle(w/'arm', derleyici, Path('build/kem_os_comb.kem')))
