"""zip/unzip kâhini ile gerçek QEMU VFS'de ZIP açma ve CRC doğrulaması."""
from io import BytesIO
from pathlib import Path
import re
import struct
import subprocess
import sys
from zipfile import ZIP_DEFLATED, ZipFile

from ag_arac_kahin import komut
from boru_kahin import BoruConsole
from dalga12_fat import Fat
from dalga12_kahin import boot
from surec_imaj import imajlar


class Akis(BytesIO):
    def seek(self, *args):
        raise OSError('konumsuz çıktı')


def kos(w):
    src = w / 'konak'
    (src / 'alt').mkdir(parents=True)
    (src / 'sakli.txt').write_bytes(b'Sakli dosya\n')
    (src / 'alt' / 'akim.txt').write_bytes(b'Akim satiri\n' * 331)
    archive = w / 'girdi.zip'
    for sec, ad in (('-0', 'sakli.txt'), ('-9', 'alt/akim.txt')):
        subprocess.run(['zip', '-q', sec, archive, ad], cwd=src, check=True)
    ornek = subprocess.check_output(['unzip', '-l', archive])
    liste = [(int(n), a) for n, a in re.findall(rb'^\s+(\d+)\s+\d{4}-\d\d-\d\d\s+\d\d:\d\d\s+(.+)$', ornek, re.M)]
    assert len(liste) == 2, ornek
    with ZipFile(archive) as z:
        assert [g.compress_type for g in z.infolist()] == [0, 8]
    bozuk = bytearray(archive.read_bytes())
    ilk = 30 + sum(struct.unpack_from('<HH', bozuk, 26))
    bozuk[ilk] ^= 1
    akis = Akis()
    with ZipFile(akis, 'w', compression=ZIP_DEFLATED) as z:
        z.writestr('tanimsiz.txt', b'zip veri tanimlayicisi\n' * 5)
    usb, nvme, sata = imajlar(w, {}, dosyalar={
        'girdi.zip': archive.read_bytes(), 'bozuk.zip': bozuk, 'akis.zip': akis.getvalue(),
    })
    with boot(w, usb[0], nvme, sata, ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)
        komut(c, 'bagla --yazilabilir usb0p2')
        komut(c, 'cd /diskler/usb0p2/veri')
        beklenen = [b'dosya %d %s' % x for x in liste]
        assert komut(c, 'arsiv liste girdi.zip').splitlines()[:-1] == beklenen
        c.expected = c.output()
        c.run('arsiv ac bozuk.zip', b'HATA ZIP CRC32\n')
        c.run('cat sakli.txt', b'HATA bulunamadi\n')
        c.run('arsiv ac girdi.zip')
        c.run('arsiv ac akis.zip')
        c.run('sync')
    fat = Fat(usb[1].read())
    for _, ad in liste:
        oracle = subprocess.check_output(['unzip', '-p', archive, ad.decode()])
        assert fat.get('/VERI/' + ad.decode()) == oracle, ad
    assert fat.get('/VERI/tanimsiz.txt') == b'zip veri tanimlayicisi\n' * 5
    print('ZIP saklı, deflate, veri tanımlayıcısı ve CRC32 doğrulandı')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
