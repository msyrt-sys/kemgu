"""QEMU ext2 ağacındaki bul süzgeçlerini GNU find ile karşılaştırır."""
import os
from pathlib import Path
import subprocess
import sys

from boru_kahin import BoruConsole
from dalga12_imaj import DATA, gpt
from dalga12_kahin import boot, wait_for
from surec_imaj import imajlar


def kos(w):
    a = w / 'dizin'
    (a / 'alt').mkdir(parents=True)
    t = 1767225600
    for ad, n, sure in (('alt/buyuk.bin', 2049, t+7), ('alt/az.txt', 2, t+9),
                        ('buyuk-eski.bin', 4096, t-1), ('esik.txt', 9, t)):
        f = a / ad
        f.write_bytes(b'x' * n)
        os.utime(f, (sure, sure))
    imaj = w / 'ext2.img'
    with imaj.open('wb') as f:
        f.truncate(64 * 1024**2)
    subprocess.run(['mke2fs', '-q', '-F', '-t', 'ext2', '-d', a, imaj], check=True)
    oracle = w / 'oracle'
    oracle.mkdir()
    subprocess.run(['debugfs', '-R', f'rdump / {oracle}', imaj], check=True, stderr=subprocess.DEVNULL)
    assert int((oracle / 'alt/buyuk.bin').stat().st_mtime) == t+7
    u, _, s = imajlar(w, {})
    n, = gpt(w / 'nvme.img', [(imaj, 0, DATA)])
    with boot(w, u[0], n, s, ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)
        c.run('bagla ext2 nvme0p1 /mnt/a')

        def karsilastir(komut, argv):
            bek = subprocess.check_output(['find', '.', *argv], cwd=oracle).splitlines()
            bek = sorted(b'/mnt/a' + x[1:] for x in bek)
            bas = seri.stat().st_size
            c.input(komut)
            sonuc = wait_for(p, lambda: (v if (v := seri.read_bytes()[bas:]).endswith(b'KABUK_HAZIR\n') else None))
            assert sorted(sonuc.splitlines()[:-1]) == bek, (komut, sonuc, bek)
            c.expected = c.output()

        karsilastir('bul /mnt/a -tip f -boyut +1024 -yeni /mnt/a/esik.txt',
                    ['-type', 'f', '-size', '+1024c', '-newer', './esik.txt'])
        karsilastir('bul /mnt/a -tip f -boyut -10', ['-type', 'f', '-size', '-10c'])
        karsilastir('bul /mnt/a -tip f -boyut 9', ['-type', 'f', '-size', '9c'])
        karsilastir('find /mnt/a -tip d', ['-type', 'd'])
        c.run('bul /mnt/a -tip x', b'HATA bul -tip f|d\n')
        c.run('bul /mnt/a -yeni /mnt/a/yok', b'HATA bulunamadi\n')
    print('bul tür, bayt boyu ve değişiklik zamanı GNU find ile eşleşti')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
