"""Konukta kabuk betiği üzerinden GNU sed eşdeğerlerini doğrula."""
from pathlib import Path
import os
import subprocess
import sys

from ag_arac_kahin import komut
from boru_kahin import BoruConsole
from dalga12_fat import Fat
from dalga12_kahin import boot, wait_for
from surec_imaj import imajlar

KOK = '/diskler/usb0p2'
METIN = b'123 aba 45\n900 abb 00\nno d4 x11\nq/z\nxxa'


def komutlar():
    return METIN, (
        ('s/[0-9]+/X/g', ['sed', '-E', 's/[0-9]+/X/g']),
        ('2,3s/a[b]+/&Y/', ['sed', '-E', '2,3s/a[b]+/&Y/']),
        ('s#q/z#y#', ['sed', '-E', 's#q/z#y#']),
        ('s/x*/Q/g', ['sed', '-E', 's/x*/Q/g']),
    )


def hata_komutu(c):
    ilk = c.ser.stat().st_size
    c.input(f'calistir -e {KOK}/veri/hata.ks')
    def son():
        gelen = c.ser.read_bytes()[ilk:]
        return gelen if gelen.endswith(b'KABUK_HAZIR\n') else None
    return wait_for(c.p, son, seconds=25)


def kos(w, tur):
    veri, emirler = komutlar()
    dosyalar = {'girdi.txt': veri}
    plan, bek = [], {}
    for i, (ifade, gnu) in enumerate(emirler, 1):
        ad = f'cikti{i}.txt'
        ifade_dosyasi = f'ifade{i}.txt'
        dosyalar[ifade_dosyasi] = (ifade + '\n').encode()
        plan.append(f'{tur} -f {KOK}/veri/{ifade_dosyasi} < {KOK}/veri/girdi.txt > {KOK}/{ad}')
        bek[ad] = subprocess.run(gnu, input=veri, capture_output=True, check=True,
                                 env={**os.environ, 'LC_ALL': 'C'}).stdout
    dosyalar['gecersiz.txt'] = b'3,2s/a/x/g\n'
    dosyalar['deneme.ks'] = ('\n'.join(plan) + '\n').encode()
    dosyalar['hata.ks'] = f'{tur} -f {KOK}/veri/gecersiz.txt < {KOK}/veri/girdi.txt\n'.encode()
    elf = f'{tur}.elf'
    u, n, s = imajlar(w, {elf: (w/elf).read_bytes()}, dosyalar=dosyalar)
    with boot(w, u[0], n, s, ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)
        komut(c, 'bagla --yazilabilir usb0p2')
        komut(c, f'calistir -e {KOK}/veri/deneme.ks', 45)
        s = komut(c, 'degistir -f /ev/veri/ifade1.txt < /ev/veri/girdi.txt')
        assert s.startswith(bek['cikti1.txt']), s
        s = hata_komutu(c)
        assert ('HATA ' + tur).encode() in s and komut(c, 'echo $?').startswith(b'2\n'), s
        c.expected = c.output()
        c.shutdown()
    fat = Fat(u[1].read())
    for ad, b in bek.items():
        assert fat.get('/' + ad) == b, (ad, fat.get('/' + ad), b)
    print(f'{tur}: {len(bek)} GNU örneği ile geçersiz ifade doğrulandı')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve(), sys.argv[2])
