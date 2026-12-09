"""USTAR liste ve açmayı GNU tar ve konuk diskinin bağımsız FAT okuyucusuyla sınar."""
from pathlib import Path
import subprocess
import sys
import tarfile

from boru_kahin import BoruConsole
from dalga12_fat import Fat
from dalga12_kahin import boot, fsck
from surec_imaj import imajlar


def arsiv(w):
    kok = w / 'tar-kok'
    kok.mkdir()
    (kok / 'alt').mkdir()
    (kok / 'alt' / 'veri.bin').write_bytes(bytes(range(256)) * 7)
    (kok / 'metin.txt').write_bytes('Ağaç İş\n'.encode())
    tar = w / 'ornek.tar'
    subprocess.run(['tar', '--format=ustar', '-cf', tar, '-C', kok, 'alt', 'metin.txt'], check=True)
    liste = subprocess.check_output(['tar', '-tvf', tar]).decode().splitlines()
    cikti = []
    beklenen = {}
    with tarfile.open(tar) as t:
        for g, satir in zip(t.getmembers(), liste, strict=True):
            ad = g.name + ('/' if g.isdir() else '')
            assert satir.endswith(' ' + ad), satir
            assert int(satir.split()[2]) == g.size
            tur = 'dizin' if satir.startswith('d') else 'dosya'
            cikti.append(f'{tur} {g.size} {ad}\n')
            if g.isfile():
                beklenen[g.name] = subprocess.check_output(['tar', '-xOf', tar, g.name])
    bozuk = bytearray(tar.read_bytes())
    bozuk[100] ^= 1
    return tar.read_bytes(), bytes(bozuk), ''.join(cikti).encode(), beklenen


def main(w):
    tar, bozuk, liste, beklenen = arsiv(w)
    usb, nvme, sata = imajlar(w, {'ornek.tar': tar, 'bozuk.tar': bozuk})
    with boot(w, usb[0], nvme, sata, ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)
        c.run('cd /diskler/usb0p2/notlar')
        c.run('arsiv liste /diskler/usb0p2/bin/ornek.tar', liste)
        c.run('arsiv ac /diskler/usb0p2/bin/bozuk.tar', b'HATA arsiv saglama\n')
        c.run('cat metin.txt', b'HATA bulunamadi\n')
        c.run('arsiv ac /diskler/usb0p2/bin/ornek.tar', b'')
        c.run('cat metin.txt', beklenen['metin.txt'])
        c.shutdown()
    fat = Fat(usb[1].read())
    for ad, veri in beklenen.items():
        assert fat.get('/NOTLAR/' + ad) == veri, ad
    fsck(w, usb[1], 'arsiv')
    print('USTAR OK liste, e2e bayt ve bozuk checksum')


if __name__ == '__main__':
    main(Path(sys.argv[1]).resolve())
