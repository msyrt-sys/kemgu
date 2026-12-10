"""Bağımsız ext3 JBD ve iki ARM EL0 süreciyle kilit/sinyal denetimi."""
from pathlib import Path
import subprocess
from traceback import print_exc

from ag_arm_derle import derle
from arm_deney_derle import deney_derle
from arm_kabuk_parite import ArmKabuk, ISTEM
from calisma_dizini import calisma_dizini
from dalga12_imaj import DATA, ESP, FAT_LEN, gpt
from dalga32_ext3_kahin import debug, fikstur as kirli_fikstur, ozet
from dalga32_ext3_meta_kahin import VERI, dogrula, fikstur as temiz_fikstur
from dalga33_arm_io_kahin import argv
from qemu_arm import qemu_ac
from surec_imaj import dosyali_fat


def kok_disk(w, bolumler):
    esp, veri, disk = (w / n for n in ('esp.fat', 'veri.fat', 'disk.img'))
    dosyali_fat(esp, {})
    dosyali_fat(veri, {})
    parcalar = gpt(disk, [(esp, 0, ESP), (veri, 0, DATA), *((imaj, 0, DATA) for imaj in bolumler)])
    return disk, parcalar[2:]


def gunluk(w, imaj):
    w.mkdir()
    kirli, bozuk, yeni, eski = kirli_fikstur(w)
    for im in (kirli, bozuk):
        with im.open('r+b') as f:
            f.truncate(FAT_LEN * 512)
    temiz, hedef, jbd, sira = temiz_fikstur(w, 1024)
    disk, (kirli_bolum, bozuk_bolum, temiz_bolum) = kok_disk(w, [kirli, bozuk, temiz])
    seri = w / 'seri'
    with seri.open('wb') as f, qemu_ac(argv(imaj, disk), stdin=subprocess.PIPE, stdout=f) as p:
        c = ArmKabuk(seri, p)
        c.bekle(ISTEM)
        c.komut('bagla ext3 virtio0p4 /mnt/bozuk', b'HATA ext3 gunluk super bloku\n')
        c.komut('bagla ext3 virtio0p3 /mnt/gunluk', b'')
        c.komut('cat /mnt/gunluk/yeni.txt', yeni)
        c.komut('cat /mnt/gunluk/iptal.txt', eski)
        c.komut('cat /mnt/gunluk/eski.txt', b'HATA bulunamadi\n')
        c.komut('yaz /mnt/gunluk/yeni.txt degisti', b'HATA ext2 salt okunur\n')
        c.komut('bagla ext3-meta virtio0p5 /mnt/meta', b'')
        c.komut('bagla ext3 virtio0p5 /mnt/ikinci', b'HATA ext2 bolum zaten bagli\n')
        c.komut('kip 640 /mnt/meta/dosya.txt', b'')
        c.komut('sahiplik 1000:42 /mnt/meta/dosya.txt', b'')
        c.komut('cat /mnt/meta/dosya.txt', VERI)
        c.komut('sync', b'')
    assert kirli_bolum.read() == kirli.read_bytes()
    assert bozuk_bolum.read() == bozuk.read_bytes()
    son = w / 'son.ext3'
    son.write_bytes(temiz_bolum.read())
    dogrula(son, 1024, hedef, jbd, sira, '')
    print('ARM JBD OK salt okunur oynatma, geri çekilen ve eksik işlem, kip ve sahiplik', flush=True)


def surec(w, imaj):
    w.mkdir()
    ext2 = w / 'kilit.ext2'
    subprocess.run(['mke2fs', '-q', '-F', '-t', 'ext2', '-b', '1024',
                    ext2, str(FAT_LEN * 512 // 1024)], check=True)
    dosya = w / 'ortak.txt'
    dosya.write_bytes(b'ortak inode\n')
    debug(ext2, '-w', '-R', f'write {dosya} /ortak.txt')
    debug(ext2, '-w', '-R', 'ln /ortak.txt /ikinci.txt')
    debug(ext2, '-w', '-R', 'set_inode_field /ortak.txt links_count 2')
    disk, _ = kok_disk(w, [ext2])
    once = ozet(disk)
    seri = w / 'seri'
    with seri.open('wb') as f, qemu_ac(argv(imaj, disk, ('-smp', '2')), stdin=subprocess.PIPE, stdout=f) as p:
        c = ArmKabuk(seri, p)
        sonuc = c.bekle(b'ARM PARITE SON\n')
        assert sonuc.endswith(b'ARM KILIT 0 0\nARM SINYAL 143 0\nARM PARITE SON\n'), sonuc
    assert once == ozet(disk)
    print('ARM EL0 OK iki CPU, iki inode adı, çerçeve geri yükleme, durdur/sürdür ve TERM', flush=True)


def kos(w, ad):
    derleyici = Path('build') / ad
    ana = derle(w / 'cekirdek', derleyici, Path('build/kem_os_comb.kem'))
    deney = w / 'deney'
    deney.mkdir()
    el0 = deney_derle(deney, 'dalga33_arm_kilit_sinyal_konuk.kem', derleyici=derleyici)
    gunluk(w / 'ext3', ana)
    surec(w / 'el0', el0)


if __name__ == '__main__':
    hatalar = []
    for ad in ('kemgu', 'codegen'):
        try:
            with calisma_dizini(prefix=f'd33-arm-fs-{ad}-') as w:
                kos(Path(w), ad)
        except (AssertionError, RuntimeError, subprocess.CalledProcessError, TimeoutError) as e:
            print_exc()
            hatalar.append((ad, str(e)))
    assert not hatalar, hatalar
