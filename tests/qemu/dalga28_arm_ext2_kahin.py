"""ARM virtio-blk ext2 bağını ve sembolik hedefleri bağımsız diskle doğrular."""
import argparse
from pathlib import Path
import subprocess
from uuid import UUID

from ag_arm_derle import derle
from arm_kabuk_parite import ArmKabuk, ISTEM, komut, qemu_ac
from calisma_dizini import calisma_dizini
from dalga12_imaj import DATA, ESP, FAT_LEN, gpt
from ext2_meta_kahin import imaj_yap
from surec_imaj import dosyali_fat

LINUX = UUID('0FC63DAF-8483-4772-8E79-3D69D8477DE4')


def kos(w, cekirdek):
    w.mkdir()
    esp, veri, disk = (w/ad for ad in ('esp.fat', 'veri.fat', 'disk.img'))
    dosyali_fat(esp, {})
    dosyali_fat(veri, {})
    d = w/'ext2'
    d.mkdir()
    imaj = imaj_yap(d, dosyalar={'alt/veri.txt': 'Günlük İş\n'.encode()},
                    baglantilar={'goreli': 'alt/veri.txt', 'mutlak': '/alt/veri.txt',
                                 'uzun': './'*33 + 'alt/veri.txt', 'dongu': 'dongu'})
    boyut = imaj.stat().st_size
    beklenen = subprocess.check_output(['debugfs', '-R', 'cat /alt/veri.txt', imaj])
    once = imaj.read_bytes()
    with imaj.open('r+b') as f:
        f.truncate(FAT_LEN * 512)
    # Açılış ikinci bölümü /ev olarak bağlar. Yanlış süper blok deneyi
    # bağlanmamış dördüncü bölümde aynı FAT32 içeriğini kullanır.
    _, _, bolum, _ = gpt(disk, [(esp, 0, ESP), (veri, 0, DATA), (imaj, 0, LINUX), (veri, 0, LINUX)])
    seri = w/'seri'
    argv = komut(['-display', 'none', '-kernel', str(cekirdek), '-monitor', 'none',
                  '-nic', 'none', '-global', 'virtio-mmio.force-legacy=false',
                  '-drive', f'file={disk},format=raw,if=none,id=d0',
                  '-device', 'virtio-blk-device,drive=d0', '-serial', 'stdio'])
    with seri.open('wb') as f, qemu_ac(argv, stdin=subprocess.PIPE, stdout=f) as p:
        c = ArmKabuk(seri, p)
        c.bekle(ISTEM)
        c.komut('bagla ext2 virtio0p4 /mnt/bozuk', b'HATA ext2 super blok imzasi\n')
        c.komut('bagla ext2 virtio0p3 /mnt/veri', b'')
        c.komut('ls /mnt/veri/alt', b'veri.txt\n')
        for yol in ('alt/veri.txt', 'goreli', 'mutlak', 'uzun'):
            c.komut('cat /mnt/veri/' + yol, beklenen)
        c.komut('cat /mnt/veri/dongu', b'HATA ELOOP\n')
        c.komut('yaz /mnt/veri/alt/veri.txt yeni', b'HATA ext2 salt okunur\n')
        c.komut('cat /mnt/veri/goreli', beklenen)
    with disk.open('rb') as f:
        f.seek(bolum.start * 512)
        assert f.read(boyut) == once
    print('ARM ext2: kısa ve bloklu bağ, debugfs eşitliği, değişmeyen bölüm')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--sadece', choices=('kemgu', 'codegen'))
    a = p.parse_args()
    with calisma_dizini(prefix='arm-ext2-d28-') as td:
        w = Path(td)
        for ad in ((a.sadece,) if a.sadece else ('kemgu', 'codegen')):
            imaj = derle(w/ad, Path('build')/ad, Path('build/kem_os_comb.kem'))
            kos(w/(ad+'-qemu'), imaj)


if __name__ == '__main__':
    main()
