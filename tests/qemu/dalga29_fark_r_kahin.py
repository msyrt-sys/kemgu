"""Dizin farkının sırası, hunk'ları ve dönüş kodu GNU diff ile eşleşir."""
import os
from pathlib import Path
import subprocess
import sys

from boru_kahin import BoruConsole
from dalga12_fat import Fat
from dalga12_kahin import boot
from surec_elf import derle
from surec_imaj import imajlar

DIZIN = ('sol', 'sol/alt', 'sag', 'sag/alt', 'sag/tur')
DOSYA = {'sol/alt/satir.txt': 'önce', 'sag/alt/satir.txt': 'sonra',
         'sol/ayni.txt': 'eşit', 'sag/ayni.txt': 'eşit',
         'sol/tek.txt': 'sol', 'sag/son.txt': 'sag', 'sol/tur': 'dosya'}
CIKIS = '/diskler/usb0p2'


def referans(w):
    for d in DIZIN:
        (w / d).mkdir()
    for ad, veri in DOSYA.items():
        (w / ad).write_bytes(veri.encode())
    r = subprocess.run(['diff', '-ru', 'sol', 'sag'], cwd=w, capture_output=True, check=False,
                       env={**os.environ, 'LC_ALL': 'C'})
    assert r.returncode == 1 and not r.stderr, r.stderr
    # GNU yalnız dosya üstbilgilerine zaman damgasını ekler.
    return b''.join(s.split(b'\t', 1)[0] + b'\n' if s.startswith((b'--- ', b'+++ ')) else s
                    for s in r.stdout.splitlines(keepends=True))


def kos(w):
    elf = w / 'fark.elf'
    derle(os.environ['SUREC_KAHIN_DERLEYICI'], Path('test/kullanici/fark.kem'), elf)
    bek = referans(w)
    usb, nvme, sata = imajlar(w, {elf.name: elf.read_bytes()})
    with boot(w, usb[0], nvme, sata, ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)
        c.run('bagla yaz usb0p2')
        c.run('cd /ram')
        for d in DIZIN:
            c.run(f'mkdir {d}')
        for ad, veri in DOSYA.items():
            c.run(f'yaz {ad} {veri}')
        c.run('fark -r sol sag > /diskler/usb0p2/agac.txt')
        c.run('echo $?', b'1\n')
        c.run(f'fark -r sol sol > {CIKIS}/ayni.txt')
        c.run('echo $?', b'0\n')
        c.run(f'fark -r sol yok > {CIKIS}/yok.txt 2>{CIKIS}/hata.txt')
        c.run('echo $?', b'2\n')
    fat = Fat(usb[1].read())
    sonuc = fat.get('/agac.txt')
    assert sonuc == bek, (sonuc, bek)
    assert fat.get('/ayni.txt') == b''
    assert fat.get('/yok.txt') == b''
    assert fat.get('/hata.txt') == b'HATA fark -r iki dizin gerekli\n'
    print('fark -r: GNU diff -ru, iki düzey, eksik girdi, dosya/dizin ve 0/1/2 çıkış kodları aynı')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
