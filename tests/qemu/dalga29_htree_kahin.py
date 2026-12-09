"""Gerçek ext4 dir_index ağacının adları ve verileri debugfs ile eşleşir."""
from pathlib import Path
import re
import subprocess
import sys

from ag_arac_kahin import komut
from boru_kahin import BoruConsole
from dalga12_imaj import DATA, gpt
from dalga12_kahin import boot, wait_for
from surec_imaj import imajlar


def debugfs(imaj, istek):
    return subprocess.check_output(['debugfs', '-R', istek, imaj], stderr=subprocess.DEVNULL)


def yap(w):
    kok = w / 'kok' / 'kalabalik'
    kok.mkdir(parents=True)
    for i in range(370):
        (kok / f'f{i:04}.txt').write_text(f'ext4 htree {i}\n')
    derin = kok.parent / 'derin'
    derin.mkdir()
    for i in range(670):
        (derin / (f'g{i:04}' + 'x' * 212)).touch()
    (derin / 'kisa.txt').write_bytes(b'ic dx dugumu\n')
    imaj = w / 'dx.img'
    with imaj.open('wb') as f:
        f.truncate(64 * 1024 ** 2)
    subprocess.run(['mke2fs', '-q', '-F', '-t', 'ext4', '-b', '1024',
                    '-O', 'dir_index', '-d', str(kok.parent), str(imaj)], check=True)
    duzenli = subprocess.run(['e2fsck', '-fyD', str(imaj)], capture_output=True)
    assert duzenli.returncode in (0, 1), duzenli.stderr + duzenli.stdout
    dx = debugfs(imaj, 'htree_dump /kalabalik')
    assert b'Root node dump:' in dx and b'Indirect levels:' in dx, dx[:500]
    derin_dx = debugfs(imaj, 'htree_dump /derin')
    assert re.search(rb'Indirect levels: [12]', derin_dx), derin_dx[:500]
    ls = set(re.findall(rb'f\d{4}\.txt', debugfs(imaj, 'ls -p /kalabalik')))
    assert len(ls) == 370
    return imaj, ls


def kos(w):
    imaj, bek = yap(w)
    usb, _, sata = imajlar(w, {})
    nvme, = gpt(w / 'dx-nvme.img', [(imaj, 0, DATA)])
    with boot(w, usb[0], nvme, sata, ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)
        komut(c, 'bagla ext4 nvme0p1 /mnt/dx')
        adlar = re.findall(rb'^f\d{4}\.txt$', komut(c, 'ls /mnt/dx/kalabalik'), re.M)
        assert len(adlar) == len(bek) and set(adlar) == bek, (len(adlar), len(bek))
        for i in (0, 170, 369):
            ad = f'/kalabalik/f{i:04}.txt'
            assert debugfs(imaj, f'cat {ad}') in komut(c, 'cat /mnt/dx' + ad)
        assert debugfs(imaj, 'cat /derin/kisa.txt') in komut(c, 'cat /mnt/dx/derin/kisa.txt')
        once = seri.stat().st_size
        c.input('cat /mnt/dx/kalabalik/yok.txt')
        cikti = wait_for(p, lambda: (x if (x := seri.read_bytes()[once:]).endswith(b'KABUK_HAZIR\n') else None))
        assert cikti == b'HATA bulunamadi\nKABUK_HAZIR\n', cikti
    print('ext4 HTree: debugfs ile 370 ad, dört dosya ve iç dx düğümü eşleşti')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
