"""Etiket, arama ve kalıcı ext2 kayıtlarını ayrı gözlemlerle denetle."""
import os
from pathlib import Path
import subprocess
import sys

from dalga12_imaj import DATA, gpt
from dalga12_kahin import boot
from dalga33_bicim_kahin import BicimConsole, program
from surec_elf import derle
from surec_imaj import imajlar


BIR = 'İş [okul] bir ağaç\n'
IKI = 'Yol [gezi] ağaç yolu\n'
KAYITLAR = 'İş\tokul\tbir ağaç\nYol\tgezi\tağaç yolu\n'.encode()


def kos(w):
    elf = w / 'notlar.elf'
    derle(Path(os.environ['SUREC_KAHIN_DERLEYICI']), Path('test/kullanici/notlar.kem'), elf)
    dosyalar = w / 'defter-kok'
    (dosyalar / 'defter').mkdir(parents=True)
    (dosyalar / 'bozuk').mkdir()
    (dosyalar / 'bozuk' / '.notlar.tsv').write_bytes(b'Yarim\tokul\tsonu eksik')
    ext2 = w / 'notlar.ext2'
    subprocess.run(['mke2fs', '-q', '-F', '-t', 'ext2', '-b', '1024',
                    '-d', dosyalar, ext2, '4096'], check=True)
    usb, _, sata = imajlar(w, {elf.name: elf.read_bytes()})
    nvme, = gpt(w / 'notlar-nvme.img', [(ext2, 0, DATA)], bolum_sektor=8192)
    secenek = {'klavye': 'ps2', 'ag_aygitlari': ('-nic', 'none')}
    with boot(w, usb[0], nvme, sata, **secenek) as (q, p, seri):
        c = BicimConsole(w, q, p, seri)
        c.run('bagla ext2-rw nvme0p1 /mnt/not')
        c.run('cd /mnt/not/defter')
        program(c, 'notlar', 'notlar listele', b'')
        program(c, 'notlar', 'notlar ekle İş okul bir ağaç', b'')
        program(c, 'notlar', 'notlar ekle Yol gezi ağaç yolu', b'')
        program(c, 'notlar', 'notlar listele okul', BIR.encode())
        program(c, 'notlar', 'notlar ara iş', BIR.encode())
        program(c, 'notlar', 'notlar ara ağaç', (BIR + IKI).encode())
        program(c, 'notlar', 'notlar ara sinav', b'', 1)
        program(c, 'notlar', 'notlar ekle Eksik okul',
                b'HATA notlar ekle <baslik> <etiket> <metin> | listele [etiket] | ara <metin>\n', 2)
        c.run('cd /mnt/not/bozuk')
        program(c, 'notlar', 'notlar listele', b'HATA not satiri bozuk\n', 3)
        c.run('sync')
        c.shutdown()
    with boot(w, usb[0], nvme, sata, **secenek) as (q, p, seri):
        c = BicimConsole(w, q, p, seri)
        c.run('bagla ext2 nvme0p1 /mnt/not')
        c.run('cd /mnt/not/defter')
        program(c, 'notlar', 'notlar listele', (BIR + IKI).encode())
        program(c, 'notlar', 'notlar ekle Salt okul hayir', b'HATA not defteri yazilamadi\n', 3)
        c.shutdown()
    ext2.write_bytes(nvme.read())
    sonuc = subprocess.check_output(['debugfs', '-R', 'cat /defter/.notlar.tsv', ext2])
    assert sonuc == KAYITLAR, (sonuc, KAYITLAR)
    subprocess.run(['e2fsck', '-fn', ext2], check=True)
    print('NOTLAR OK etiket, Türkçe arama, salt okunur montaj ve ext2 baytları', flush=True)


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
