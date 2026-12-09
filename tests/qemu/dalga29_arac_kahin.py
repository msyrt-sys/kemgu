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


# Mevcut araç kapısına Dalga 29 senaryoları 6 ve 7 eklenecek.
VERI_6 = {
    'kes.txt': b'a:b:c:d\nabc\n:x::z:\nson:alan:uc\n',
    'yazi.txt': b'Bir iki\ncizgi J\nSON!\nbitis',
}
ARACLAR_6 = (
    ('bas -n 2 yazi.txt', ['head', '-n', '2', 'yazi.txt'], 'bas.txt', 0),
    ('son -n 2 yazi.txt', ['tail', '-n', '2', 'yazi.txt'], 'son.txt', 0),
    ('son -n 0 yazi.txt', ['tail', '-n', '0', 'yazi.txt'], 'bos.txt', 0),
    ('kes -d : -f 2,4- kes.txt', ['cut', '-d', ':', '-f', '2,4-', 'kes.txt'], 'ks.txt', 0),
    ('cevir a-z A-Z < yazi.txt', ['tr', 'a-z', 'A-Z'], 'cv.txt', 0),
    ('cevir ABC x < yazi.txt', ['tr', 'ABC', 'x'], 'cv2.txt', 0),
)


VERI_7 = {
    'ilk.txt': b'\n'.join(f'line{i:02d}'.encode() for i in range(1, 22)),
    'ikinci.txt': b'\n'.join(({2: b'bas', 20: b'son'}.get(i, f'line{i:02d}'.encode()))
                            for i in range(1, 22)) + b'\n',
    'ara.txt': b'ALPHA\nbeta\nAlPhA bir\nAlpHA\n\nson',
}
ARACLAR_7 = (
    ('fark ilk.txt ikinci.txt', ['diff', '-u', 'ilk.txt', 'ikinci.txt'], 'fark.txt', 1),
    ('fark ilk.txt ilk.txt', ['diff', '-u', 'ilk.txt', 'ilk.txt'], 'bos.txt', 0),
    ('ara -ni alpha ara.txt', ['grep', '-Eni', 'alpha', 'ara.txt'], 'aran.txt', 0),
    ('ara -niv alpha ara.txt', ['grep', '-Eniv', 'alpha', 'ara.txt'], 'arav.txt', 0),
    ('ara -ni [A-C]lpha ara.txt', ['grep', '-Eni', '[A-C]lpha', 'ara.txt'], 'arak.txt', 0),
    ('ara yok ara.txt', ['grep', '-E', 'yok', 'ara.txt'], 'aray.txt', 1),
)


def kos(w, senaryo):
    programlar = {}
    if senaryo == 'sira':
        adlar = ('sort', 'uniq', 'say')
        girdiler = GIRDILER
        ornekler = tuple((*o, 0) for o in ORNEKLER)
        olumsuz = ('sirala -k 0 sayi.txt', b'HATA sort anahtar')
    elif senaryo == 'kes':
        adlar = ('head', 'tail', 'kes', 'cevir')
        girdiler = VERI_6
        ornekler = ARACLAR_6
        olumsuz = ('kes -d aa -f 1 kes.txt', b'HATA kes ayrac bir bayt olmali')
    else:
        adlar = ('fark', 'grep')
        girdiler = VERI_7
        ornekler = ARACLAR_7
        olumsuz = ('ara -z alpha ara.txt', b'HATA ara')
    for ad in adlar:
        elf = w / (ad + '.elf')
        derle(os.environ['SUREC_KAHIN_DERLEYICI'], Path('test/kullanici') / (ad + '.kem'), elf)
        programlar[elf.name] = elf.read_bytes()

    for ad, veri in girdiler.items():
        (w / ad).write_bytes(veri)
    konak = dict(os.environ, LC_ALL='C')
    beklenen = {}
    for girdi, argv, hedef, rc in ornekler:
        std = girdiler['yazi.txt'] if '< yazi.txt' in girdi else None
        sonuc = subprocess.run(argv, cwd=w, env=konak, input=std, capture_output=True)
        assert sonuc.returncode == rc, (argv, sonuc.returncode, sonuc.stderr)
        beklenen[hedef] = sonuc.stdout

    usb, nvme, sata = imajlar(w, programlar, dosyalar=girdiler)
    with boot(w, usb[0], nvme, sata) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)
        komut(c, 'bagla --yazilabilir usb0p2')
        komut(c, 'cd /diskler/usb0p2/veri')
        for girdi, _, hedef, rc in ornekler:
            komut(c, f'{girdi} > {hedef}')
            cikti = komut(c, 'echo $?')
            assert cikti == b'%d\nKABUK_HAZIR\n' % rc, (girdi, cikti)
        ilk = seri.stat().st_size
        c.input(olumsuz[0])
        cikti = wait_for(p, lambda: (v if (v := seri.read_bytes()[ilk:]).endswith(b'KABUK_HAZIR\n') else None))
        assert olumsuz[1] in cikti and b'cikis=2]' in cikti, cikti

    fat = Fat(usb[1].read())
    for hedef, referans in beklenen.items():
        sonuc = fat.get('/VERI/' + hedef)
        if hedef == 'fark.txt':
            assert sonuc.startswith(b'--- ilk.txt\n+++ ikinci.txt\n'), sonuc
            sonuc, referans = (b''.join(v.splitlines(keepends=True)[2:]) for v in (sonuc, referans))
        assert sonuc == referans, (hedef, sonuc, referans)
    fat.verify_info()
    print(f'{len(beklenen)} konuk dosyası GNU kâhiniyle aynı ve FAT sayaçları tutarlı', flush=True)


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve(), os.environ.get("DALGA29_ARAC", "sira"))
