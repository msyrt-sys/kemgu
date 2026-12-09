"""GNU sha256sum/md5sum/base64 ile QEMU kabuk çıktısı karşılaştırması."""
from pathlib import Path
import subprocess
import sys

from ag_arac_kahin import komut
from boru_kahin import BoruConsole
from dalga12_fat import Fat
from dalga12_kahin import boot
from surec_imaj import imajlar


def kos(w):
    veri = bytes(range(256)) * 7 + b'\0\xff\0'
    (w / 'veri.bin').write_bytes(veri)
    (w / 'bos.txt').touch()
    u, n, s = imajlar(w, {}, dosyalar={'veri.bin': veri, 'bos.txt': b'', 'bozuk.b64': b'Zg=K\n'})
    b64 = subprocess.check_output(['base64', 'veri.bin'], cwd=w)
    with boot(w, u[0], n, s, ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)
        komut(c, 'bagla --yazilabilir usb0p2')
        c.expected = c.output()
        c.run('cd /diskler/usb0p2/veri')
        for algoritma in ('sha256', 'md5'):
            for dosya in ('veri.bin', 'bos.txt'):
                bek = subprocess.check_output([algoritma + 'sum', dosya], cwd=w)
                c.run(f'ozet {algoritma} {dosya}', bek)
        c.run('base64 kodla veri.bin kod.b64')
        c.run('base64 coz kod.b64 sonuc.bin')
        c.run('base64 coz bozuk.b64 olmadi.bin', b'HATA base64 dolgu\n')
        c.run('cat olmadi.bin', b'HATA bulunamadi\n')
        c.run('ozet sha1 veri.bin', b'HATA ozet sha256|md5 <dosya>\n')
        c.run('sync')
    fat = Fat(u[1].read())
    assert fat.get('/VERI/kod.b64') == b64
    assert fat.get('/VERI/sonuc.bin') == subprocess.check_output(['base64', '-d'], input=b64)
    print('SHA-256, MD5, Base64 ve bozuk dolgu GNU araçlarıyla doğrulandı')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
