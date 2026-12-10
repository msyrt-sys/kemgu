"""Konukta kabuk betiği üzerinden GNU sed ve awk eşdeğerlerini doğrula."""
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
ALAN = b'ali 3\n  bora\t27\nale\nada 4.25\n'
CSV = b'a:3.25:ilk\nb:-2.5:ikinci\n:12:\nc:abc:son\n'


def komutlar(tur):
    if tur == 'gruplar':
        ifadeler = [r's/([a-z]+)([0-9]+)/\2:\1/g',
                    r's/(^a)|([a-z])/\1-\2/g',
                    r's/([a-z]+)([0-9]+)?/\1[\2]/g']
        return [('degistir', i, ['sed', '-E', i], 'girdi.txt') for i in ifadeler]
    if tur == 'degistir':
        ifadeler = ['s/[0-9]+/X/g', '2,3s/a[b]+/&Y/', 's#q/z#y#', 's/x*/Q/g']
        return [('degistir', i, ['sed', '-E', i], 'girdi.txt') for i in ifadeler]
    return [
        ('alanla', '{print $2}', ['gawk', '{print $2}'], 'girdi.txt'),
        ('alanla', '{t += $2} END {print t}', ['gawk', '{t += $2} END {print t}'], 'girdi.txt'),
        ('alanla -F :', '{print $3}', ['gawk', '-F', ':', '{print $3}'], 'csv.txt'),
        ('alanla -F :', '{s += $2} END {print s}', ['gawk', '-F', ':', '{s += $2} END {print s}'], 'csv.txt'),
    ]


def hata_komutu(c):
    ilk = c.ser.stat().st_size
    c.input(f'calistir -e {KOK}/veri/hata.ks')
    def son():
        gelen = c.ser.read_bytes()[ilk:]
        return gelen if gelen.endswith(b'KABUK_HAZIR\n') else None
    return wait_for(c.p, son, seconds=25)


def kos(w, tur):
    emirler = komutlar(tur)
    dosyalar = {'girdi.txt': METIN if tur in ('degistir','gruplar') else ALAN, 'csv.txt': CSV}
    plan, bek = [], {}
    for i, (konuk, ifade, gnu, dosya) in enumerate(emirler, 1):
        ad = f'cikti{i}.txt'
        ifade_dosyasi = f"{'grup' if tur == 'gruplar' else 'ifade'}{i}.txt"
        dosyalar[ifade_dosyasi] = (ifade + '\n').encode()
        plan.append(f'{konuk} -f {KOK}/veri/{ifade_dosyasi} < {KOK}/veri/{dosya} > {KOK}/{ad}')
        bek[ad] = subprocess.run(gnu, input=dosyalar[dosya], capture_output=True, check=True,
                                 env={**os.environ, 'LC_ALL': 'C'}).stdout
    if tur == 'gruplar':
        dosyalar['gecersiz.txt'] = rb's/(a)/\2/' + b'\n'
    else:
        dosyalar['gecersiz.txt'] = b'3,2s/a/x/g\n' if tur == 'degistir' else b'{print $x}\n'
    dosyalar['deneme.ks'] = ('\n'.join(plan) + '\n').encode()
    uygulama = 'degistir' if tur == 'gruplar' else tur
    dosyalar['hata.ks'] = f'{uygulama} -f {KOK}/veri/gecersiz.txt < {KOK}/veri/girdi.txt\n'.encode()
    elf = f'{uygulama}.elf'
    u, n, s = imajlar(w, {elf: (w/elf).read_bytes()}, dosyalar=dosyalar)
    with boot(w, u[0], n, s, ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)
        komut(c, 'bagla --yazilabilir usb0p2')
        komut(c, f'calistir -e {KOK}/veri/deneme.ks', 45)
        if tur == 'gruplar':
            s = komut(c, 'degistir -f /ev/veri/grup1.txt < /ev/veri/girdi.txt')
            assert s.startswith(bek['cikti1.txt']), s
        elif tur == 'degistir':
            s = komut(c, 'degistir -f /ev/veri/ifade1.txt < /ev/veri/girdi.txt')
            assert s.startswith(bek['cikti1.txt']), s
        else:
            s = komut(c, 'alanla -F : -f /ev/veri/ifade3.txt < /ev/veri/csv.txt')
            assert s.startswith(bek['cikti3.txt']), s
        s = hata_komutu(c)
        assert ('HATA ' + uygulama).encode() in s and komut(c, 'echo $?').startswith(b'2\n'), s
        c.expected = c.output()
        c.shutdown()
    fat = Fat(u[1].read())
    for ad, b in bek.items():
        assert fat.get('/' + ad) == b, (ad, fat.get('/' + ad), b)
    print(f'{tur}: {len(bek)} GNU örneği ile geçersiz ifade doğrulandı')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve(), sys.argv[2])
