"""Derin yol, taşıma ve FAT32 zaman damgası için gerçek QEMU kapıları."""
import argparse
from datetime import datetime
from pathlib import Path
import shutil
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'qemu'))

from dalga12_fat import Fat
from dalga12_kahin import boot, fsck, wait_for
from boru_kahin import BoruConsole
from surec_imaj import imajlar

RTC = datetime(2031, 6, 15, 10, 20, 30)
UZUN_AD = 'a' * 251 + '.txt'


def derin(c):
    c.run('cd /ev')
    yollar = [f'katman-{i:02}' for i in range(9)]
    for ad in yollar:
        c.run(f'mkdir {ad}')
        c.run(f'cd ./{ad}')
    c.run('cd ..')
    c.run('cd .')
    c.run(f'cd {yollar[-1]}')
    yol = '/' + '/'.join(yollar)
    c.run('pwd', ('/ev' + yol + '\n').encode())
    c.run(f'yaz {UZUN_AD} uzun-yol')
    c.run(f'cat /ev{yol}/{UZUN_AD}', b'uzun-yol\n')
    c.run(f'cat {UZUN_AD}x', b'HATA uzun bilesen\n')
    return {f'{yol}/{UZUN_AD}': b'uzun-yol'}


def tasi(c):
    c.run('mkdir kaynak')
    c.run('mkdir hedef')
    c.run('yaz kaynak/veri.txt satir')
    c.run('mv kaynak/veri.txt hedef')
    c.run('cat kaynak/veri.txt', b'HATA bulunamadi\n')
    c.run('cat hedef/veri.txt', b'satir\n')
    c.run('mv hedef/veri.txt kaynak/son.txt')
    c.run('yaz hedef/var.txt koru')
    c.run('mv kaynak/son.txt hedef/var.txt', b'HATA var\n')
    c.run('cat kaynak/son.txt', b'satir\n')
    c.run('cp -r --ilerleme kaynak kopya', b'cp 1/2 /kopya\ncp 2/2 /kopya/son.txt\n')
    c.run('cat kopya/son.txt', b'satir\n')
    return {'/kaynak/son.txt': b'satir', '/kopya/son.txt': b'satir', '/hedef/var.txt': b'koru'}


def saat(c):
    c.run('yaz saat.txt abc')
    c.run('ls -l saat.txt', lambda yanit: saat_satiri(yanit, 'saat.txt', 3))
    once = c.tik()
    wait_for(c.p, lambda: c.tik() - once >= 200, seconds=6)
    c.run('echo degisti > saat.txt')
    c.run('ls -l saat.txt', lambda yanit: saat_satiri(yanit, 'saat.txt', 8))
    c.run('ls -l yok.txt', b'HATA bulunamadi\n')
    return {'/saat.txt': b'degisti\n'}


def saat_satiri(yanit, ad, boy):
    kip, byt, tarih, saat, gorulen = yanit.decode().strip().split()
    assert (kip, int(byt), gorulen) == ('-', boy, ad), yanit
    gorulen = datetime.fromisoformat(f'{tarih}T{saat}')
    assert 0 <= (gorulen - RTC).total_seconds() < 60, yanit
    assert gorulen.second % 2 == 0, yanit


def kos(w, bolum):
    programlar = {'echo.elf': (w / 'echo.elf').read_bytes()} if bolum == 'saat' else {}
    usb, nvme, sata = imajlar(w, programlar)
    with boot(w, usb[0], nvme, sata, rtc_baslangic=RTC, ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)
        beklenen = {'yol': derin, 'tasi': tasi, 'saat': saat}[bolum](c)
        c.shutdown()
    veri = usb[1].read()
    fat = Fat(veri)
    for yol, icerik in beklenen.items():
        assert fat.get(yol) == icerik, yol
    fat.verify_info()
    fsck(w, usb[1], bolum)
    if bolum == 'saat':
        _, sa, ta, _, ds, dt = fat.timestamp('/saat.txt')
        assert (dt, ds) > (ta, sa)
        damga = datetime(1980 + (ta >> 9), (ta >> 5) & 15, ta & 31, sa >> 11, (sa >> 5) & 63, (sa & 31) * 2)
        assert 0 <= (damga - RTC).total_seconds() < 60, damga
    if bolum == 'yol' and shutil.which('mcopy'):
        for yol, icerik in beklenen.items():
            disk = f'{usb[1].disk}@@{usb[1].start * 512}'
            assert subprocess.check_output(['mcopy', '-i', disk, f'::{yol}', '-']) == icerik
    elif bolum == 'saat' and shutil.which('mdir'):
        disk = f'{usb[1].disk}@@{usb[1].start * 512}'
        cikti = subprocess.check_output(['mdir', '-i', disk, '::/saat.txt'], text=True)
        assert '2031-06-15' in cikti and 'saat.txt' in cikti.lower(), cikti
    elif bolum in ('yol', 'saat'):
        print(f'ATLANDI (mtools yok): {bolum}; Python FAT ve fsck.fat denetimleri tamamlandı', flush=True)
    print(f'DALGA25 DOSYA {bolum} OK', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('dizin', type=Path)
    parser.add_argument('bolum', choices=('yol', 'tasi', 'saat'))
    secim = parser.parse_args()
    kos(secim.dizin.resolve(), secim.bolum)
