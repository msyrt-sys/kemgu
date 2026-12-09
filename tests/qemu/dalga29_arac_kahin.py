"""x86 konuk metin araçlarının çıktısını LC_ALL=C GNU araçlarıyla karşılaştırır."""
import os
from pathlib import Path
import subprocess
import sys

from ag_arac_kahin import komut
from boru_kahin import BoruConsole
from dalga12_fat import Fat
from dalga12_kahin import boot, wait_for
from surec_elf import derle
from surec_imaj import imajlar


GIRDILER = {
    'sayi.txt': (b'limon 20 z\narmut -3 y\nkiraz 2 p\nvisne 0.09 a\n'
                 b'elma 0.1 b\nkivi 2 o\nmandalina -3.01 v\n'
                 b'dut 1000000000000000000000 c\n'),
    'yigin.txt': b'armut\narmut\nlimon\n\n\narmut\narmut',
}

ORNEKLER = (
    ('sirala -n -r -k 2,2 sayi.txt', ['sort', '-n', '-r', '-k', '2,2', 'sayi.txt'], 'sr.txt'),
    ('sirala -k 3,3 sayi.txt', ['sort', '-k', '3,3', 'sayi.txt'], 'sk.txt'),
    ('tekil -c yigin.txt', ['uniq', '-c', 'yigin.txt'], 'tk.txt'),
    ('say -lwc sayi.txt', ['wc', '-lwc', 'sayi.txt'], 'wc.txt'),
    ('say -l yigin.txt', ['wc', '-l', 'yigin.txt'], 'wl.txt'),
    ('say -w yigin.txt', ['wc', '-w', 'yigin.txt'], 'ww.txt'),
    ('say -c yigin.txt', ['wc', '-c', 'yigin.txt'], 'wb.txt'),
)


def kos(w):
    programlar = {}
    for ad in ('sort', 'uniq', 'say'):
        elf = w / (ad + '.elf')
        derle(os.environ['SUREC_KAHIN_DERLEYICI'], Path('test/kullanici') / (ad + '.kem'), elf)
        programlar[elf.name] = elf.read_bytes()

    for ad, veri in GIRDILER.items():
        (w / ad).write_bytes(veri)
    konak = dict(os.environ, LC_ALL='C')
    beklenen = {hedef: subprocess.check_output(argv, cwd=w, env=konak) for _, argv, hedef in ORNEKLER}

    usb, nvme, sata = imajlar(w, programlar, dosyalar=GIRDILER)
    with boot(w, usb[0], nvme, sata) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)
        komut(c, 'bagla --yazilabilir usb0p2')
        komut(c, 'cd /diskler/usb0p2/veri')
        for girdi, _, hedef in ORNEKLER:
            komut(c, f'{girdi} > {hedef}')
            cikti = komut(c, 'echo $?')
            assert cikti == b'0\nKABUK_HAZIR\n', (girdi, cikti)
        ilk = seri.stat().st_size
        c.input('sirala -k 0 sayi.txt')
        cikti = wait_for(p, lambda: (v if (v := seri.read_bytes()[ilk:]).endswith(b'KABUK_HAZIR\n') else None))
        assert b'HATA sort anahtar\n' in cikti and b'cikis=2]' in cikti, cikti

    fat = Fat(usb[1].read())
    for hedef, referans in beklenen.items():
        sonuc = fat.get('/VERI/' + hedef)
        assert sonuc == referans, (hedef, sonuc, referans)
    fat.verify_info()
    print(f'{len(beklenen)} konuk dosyası GNU sort/uniq/wc ile aynı ve FAT sayaçları tutarlı', flush=True)


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
