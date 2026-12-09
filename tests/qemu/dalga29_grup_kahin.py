"""Soldan sağa yönlendirme ve kabuk grubunun ortamını gerçek konukta ölçer."""
import os
from pathlib import Path
import subprocess
import sys

from boru_kahin import BoruConsole
from dalga12_fat import Fat
from dalga12_kahin import boot
from surec_elf import derle
from surec_imaj import imajlar


HATA_UCU = """// Kapı, iki çıktı akışının sırasını kullanıcı kipinden ayırt eder.
işlev kullanici_main(argc: tam64,argv: tam64) -> tam64 {
    sis_bayt_yaz(1,65);
    sis_bayt_yaz(2,66);
    sis_bayt_yaz(1,67);
    sis_bayt_yaz(2,68);
    sis_bayt_yaz(2,10);
    ver 0;
}
"""


def referans(w):
    konak = w / 'konak'
    konak.mkdir()
    (konak / 'girdi.txt').write_bytes(b'eklenen\n')
    subprocess.run(['bash', '-ec', r'''
        hatucu() { printf A; printf B >&2; printf C; printf 'D\n' >&2; }
        hatucu >ayri.txt 2>hata.txt
        hatucu >bir.txt 2>&1
        hatucu 2>&1 >ters.txt
        cat <girdi.txt >>bir.txt
        hatucu 2>&1 | cat >boru.txt
    '''], cwd=konak, check=True, capture_output=True)
    return {p.name: p.read_bytes() for p in konak.glob('*.txt')}


def kos(w):
    bek = referans(w)
    programlar = {}
    kaynak = w / 'hatucu.kem'
    kaynak.write_text(HATA_UCU)
    for ad, yol in [('hatucu', kaynak), ('kedi', Path('test/kullanici/kedi.kem'))]:
        elf = w / f'{ad}.elf'
        derle(os.environ['SUREC_KAHIN_DERLEYICI'], Path(yol), elf)
        programlar[elf.name] = elf.read_bytes()
    usb, nvme, sata = imajlar(w, programlar, dosyalar={'girdi.txt': bek['girdi.txt']})
    with boot(w, usb[0], nvme, sata, ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)
        c.run('bagla yaz usb0p2')
        c.run('cd /diskler/usb0p2/veri')
        c.run('hatucu >ayri.txt 2>hata.txt')
        c.run('hatucu >bir.txt 2>&1')
        c.run('hatucu 2>&1 >ters.txt', b'BD\n')
        c.run('kedi <girdi.txt >>bir.txt')
        c.run('hatucu 2>&1 | kedi >boru.txt')
        c.run('hatucu 2>&9', b'HATA 2>&1 bekleniyor\n')
        c.run('cd /ev')
        c.run('ayarla AD=dis')
        c.run('( ayarla AD=alt; cd /ram; pwd; echo $AD )', b'/ram\nalt\n')
        c.run('pwd; echo $AD', b'/ev\ndis\n')
        c.run('{ ayarla AD=ust; { cd /ram; }; echo $AD; }', b'ust\n')
        c.run('pwd; echo $AD', b'/ram\nust\n')
        c.run('( echo hayir }', b'HATA grup kapanisi eksik veya eslesmiyor\n')
        c.run('{    }', b'HATA bos kabuk grubu\n')
    fat = Fat(usb[1].read())
    for ad, veri in bek.items():
        gercek = fat.get(f'/VERI/{ad}')
        assert gercek == veri, (ad, gercek, veri)
    print('GNU Bash ile beş yönlendirme çıktısı ve grup kapsamı doğrulandı')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
