"""GNU metin araçlarını konuk ELF çıktısı ve FAT dosyalarıyla karşılaştır."""
from pathlib import Path
import os
import subprocess
import sys

from ag_arac_kahin import komut
from boru_kahin import BoruConsole
from dalga12_fat import Fat
from dalga12_kahin import boot, wait_for
from surec_imaj import imajlar

METIN = b'b iki\na ilk\na ikinci\nb bir\nb bir\na ikinci'
HAM = bytes(range(256)) * 3 + b'\0son\n'
SOZ = b'iki "uc dort" bes alt\'i\' " " son\n'
KOK = '/diskler/usb0p2'

def gnu(komut, veri):
    return subprocess.run(komut, input=veri, env={**os.environ, 'LC_ALL': 'C'},
                          capture_output=True, check=True).stdout

def hata_komutu(c, metin):
    ilk = c.ser.stat().st_size
    c.input(metin)
    def son():
        gelen = c.ser.read_bytes()[ilk:]
        return gelen if gelen.endswith(b'KABUK_HAZIR\n') else None
    return wait_for(c.p, son, seconds=25)

def kos(w):
    progs = {f'{ad}.elf': (w / f'{ad}.elf').read_bytes()
             for ad in ('tee', 'herbiri', 'echo', 'sort', 'uniq')}
    dosyalar = {'ham.bin': HAM, 'metin.txt': METIN, 'soz.txt': SOZ, 'bozuk.txt': b"a 'b\n"}
    u, n, s = imajlar(w, progs, dosyalar=dosyalar)
    with boot(w, u[0], n, s, ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = BoruConsole(w,q,p,seri)
        komut(c, 'bagla --yazilabilir usb0p2')
        for kom in (
                'tee /diskler/usb0p2/bir.bin < /ev/veri/ham.bin > /diskler/usb0p2/iki.bin',
                f'tee -a {KOK}/bir.bin < /ev/veri/ham.bin > {KOK}/uc.bin',
                'herbiri -n 2 echo < /ev/veri/soz.txt > /diskler/usb0p2/grup.txt',
                'sirala -u < /ev/veri/metin.txt > /diskler/usb0p2/sirali.txt',
                f'sirala -u -k 1,1 < /ev/veri/metin.txt > {KOK}/anahtar.txt',
                'tekil -d < /ev/veri/metin.txt > /diskler/usb0p2/cift.txt'):
            veri = komut(c, kom, 35)
            assert b'HATA' not in veri and komut(c, 'echo $?').startswith(b'0\n'), (kom, veri)
        veri = hata_komutu(c, 'herbiri -n 0 echo < /ev/veri/soz.txt')
        assert komut(c, 'echo $?').startswith(b'2\n'), veri
        veri = hata_komutu(c, 'herbiri -n 2 echo < /ev/veri/bozuk.txt')
        assert b'HATA herbiri girdi' in veri and komut(c, 'echo $?').startswith(b'2\n'), veri
        veri = hata_komutu(c, 'tee /yok/bir.bin < /ev/veri/ham.bin > /ram/yedek.bin')
        assert b'HATA tee' in veri and komut(c, 'echo $?').startswith(b'1\n'), veri
        c.expected = c.output()
        c.shutdown()
    fat = Fat(u[1].read())
    konak = w / 'gnu-tee.bin'
    cikti = gnu(['tee', konak], HAM)
    assert gnu(['tee', '-a', konak], HAM) == cikti
    bek = {'bir.bin': konak.read_bytes(), 'iki.bin': cikti, 'uc.bin': cikti,
           'grup.txt': gnu(['xargs', '-n', '2', 'echo'], SOZ),
           'sirali.txt': gnu(['sort', '-u'], METIN),
           'anahtar.txt': gnu(['sort', '-u', '-k', '1,1'], METIN),
           'cift.txt': gnu(['uniq', '-d'], METIN)}
    for ad, veri in bek.items():
        assert fat.get('/' + ad) == veri, (ad, fat.get('/' + ad), veri)
    print('GNU tee, xargs -n, sort -u ve uniq -d: dosya ve boru baytları doğrulandı')

if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
