"""QEMU SATA diski üzerinden ext2 bağlama, listeleme ve salt-okunur VFS."""
from hashlib import sha256
from pathlib import Path
import sys
from uuid import UUID

from ext2_meta_kahin import debugfs, imaj_yap

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'qemu'))
from boru_kahin import BoruConsole
from dalga12_imaj import FAT_LEN, gpt
from dalga12_kahin import boot
from surec_imaj import imajlar


def main(w):
    usb, nvme, _ = imajlar(w, {'echo.elf': (w / 'echo.elf').read_bytes()})
    fikstur = w / 'ext2'
    fikstur.mkdir(exist_ok=True)
    imaj = imaj_yap(fikstur, dosyalar={'alt/konuk.txt': b'ext2 icerigi\n', 'dosya.txt': b'disk\n'},
                    baglantilar={'alt/ic': '../dosya.txt', 'alt/dizin': '/alt',
                                 'alt/uzun': './'*34+'konuk.txt', 'alt/yanlis': 'yok',
                                 'alt/dongu': 'dongu', 'alt/ust': 'dizin/../dosya.txt'})
    linux = UUID('0FC63DAF-8483-4772-8E79-3D69D8477DE4')
    with imaj.open('r+b') as f:
        f.truncate(FAT_LEN * 512)
    sata, = gpt(w / 'sata-ext2.img', [(imaj, 0, linux)])
    once = sha256(sata.disk.read_bytes()).digest()
    beklenen = debugfs(imaj, 'cat /alt/konuk.txt').encode()
    with boot(w, usb[0], nvme, sata, ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)
        c.run('bagla ext2 nvme0p1 /mnt/bozuk', b'HATA ext2 super blok imzasi\n')
        c.run('bagla ext2 sata0p1 /mnt/veri', b'')
        c.run('ls /mnt/veri', b'lost+found/\nalt/\ndosya.txt\n')
        c.run('cd /mnt/veri/alt', b'')
        c.run('cat konuk.txt', beklenen)
        c.run('cat KONUK.TXT', b'HATA bulunamadi\n')
        c.run('cat ic', b'disk\n')
        c.run('cat dizin/konuk.txt', beklenen)
        c.run('cat uzun', beklenen)
        c.run('cat ust', b'disk\n')
        c.run('cat yanlis', b'HATA bulunamadi\n')
        c.run('cat dongu', b'HATA ext2 baglanti dongusu veya siniri\n')
        c.run('yaz konuk.txt degisti', b'HATA ext2 salt okunur\n')
        c.run('echo degisti > konuk.txt', b'HATA yonlendirme -30\n')
        c.run('cat konuk.txt', beklenen)
        c.run('bagla ext2 sata0p1 /mnt/veri', b'HATA baglama noktasi dolu\n')
        c.shutdown()
    assert once == sha256(sata.disk.read_bytes()).digest(), 'ext2 SATA diskine yazıldı'
    print('QEMU ext2: SATA/GPT, debugfs içeriği, yazma reddi ve disk SHA-256 eşit')


if __name__ == '__main__':
    main(Path(sys.argv[1]).resolve())
