"""Aynı ext2 ağacında ve girdi dosyasında GNU find/sort karşılaştırması."""
import os
from pathlib import Path
import subprocess
import sys

from boru_kahin import BoruConsole
from dalga12_fat import Fat
from dalga12_imaj import DATA, gpt
from dalga12_kahin import boot
from surec_imaj import imajlar

DOSYALAR = {
    'alt/buyuk.txt': b'x' * 33,
    'alt/tam.txt': b'x' * 32,
    'alt/az.txt': b'x',
    'alt/iki soz.txt': b'x' * 34,
    'baska.bin': b'x' * 40,
    'alt/dizin.txt/uc.bin': b'x' * 5,
    'alan.txt': b'z:2:c\na:11:b\nx::a\np:-3:q\n:6:f\nv:2:a\nq\nb:\n',
}

BUL = (
    ('bul /mnt/agac -ad *.txt -tur f -boyut +32', ('-name', '*.txt', '-type', 'f', '-size', '+32c')),
    ('bul /mnt/agac -ad *.txt -tur f', ('-name', '*.txt', '-type', 'f')),
    ('bul /mnt/agac -tur d -ad *.txt', ('-type', 'd', '-name', '*.txt')),
    ('bul /mnt/agac -ad tam.txt', ('-name', 'tam.txt')),
    ('bul /mnt/agac -ad "iki *.txt" -tur f', ('-name', 'iki *.txt', '-type', 'f')),
    ('bul /mnt/agac -ad olmayan* -tur f', ('-name', 'olmayan*', '-type', 'f')),
    ('find /mnt/agac -name *.bin', ('-name', '*.bin')),
)

SIRALA = (
    ('sirala -k 2 -t : /mnt/agac/alan.txt', ('-k', '2', '-t', ':')),
    ('sirala -n -k 2,2 -t: /mnt/agac/alan.txt', ('-n', '-k', '2,2', '-t:')),
    ('sirala -u -k 2,2 -t : /mnt/agac/alan.txt', ('-u', '-k', '2,2', '-t', ':')),
    ('sirala -k 1,2 -t : /mnt/agac/alan.txt', ('-k', '1,2', '-t', ':')),
)


def kos(w):
    agac = w / 'agac'
    for ad, veri in DOSYALAR.items():
        yol = agac / ad
        yol.parent.mkdir(parents=True, exist_ok=True)
        yol.write_bytes(veri)
    (agac / 'alt/bag.txt').symlink_to('buyuk.txt')
    imaj = w / 'agac.img'
    with imaj.open('wb') as f:
        f.truncate(64 * 1024**2)
    subprocess.run(['mke2fs', '-q', '-F', '-t', 'ext2', '-d', agac, imaj], check=True)
    usb, _, sata = imajlar(w, {'sort.elf': (w/'sort.elf').read_bytes()})
    nvme, = gpt(w / 'bul-nvme.img', [(imaj, 0, DATA)])
    env = dict(os.environ, LC_ALL='C')
    referanslar = {}
    with boot(w, usb[0], nvme, sata, ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)
        c.run('bagla ext2 nvme0p1 /mnt/agac')

        for komut, secenekler in BUL:
            bulunan = subprocess.check_output(['find', '.', *secenekler], env=env, cwd=agac)
            beklenen = sorted(b'/mnt/agac' + yol[1:] for yol in bulunan.splitlines())
            def dogrula(cikti):
                assert sorted(cikti.splitlines()) == beklenen, (komut, cikti, beklenen)
            c.run(komut, dogrula)

        c.run('bul /mnt/agac -tur x', b'HATA bul -tur f|d\n')
        c.run('bul /mnt/agac -ad', b'HATA bul suzgec degeri eksik\n')
        for i, (komut, secenekler) in enumerate(SIRALA):
            ad = f'sort{i}.txt'
            referanslar[ad] = subprocess.check_output(['sort', *secenekler, 'alan.txt'], env=env, cwd=agac)
            c.run(f'{komut} > /ev/{ad}', b'')
            c.run('echo $?', b'0\n')
        c.run('sirala -k 2 -t aa /mnt/agac/alan.txt > /ev/hata.txt', b'HATA sort ayrac bir bayt olmali\n')
        c.run('echo $?', b'2\n')
        c.shutdown()

    fat = Fat(usb[1].read())
    for ad, beklenen in referanslar.items():
        sonuc = fat.get('/' + ad)
        assert sonuc == beklenen, (ad, sonuc, beklenen)
    print('BUL/SIRALA OK GNU find tür, ad ve bayt sınırı, GNU sort ayracı ve boş alanları')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
