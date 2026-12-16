"""Sıcak ext2'de aynı dosyayı kök ve sahip kimliğiyle dönüşümlü ölç."""
from hashlib import sha256
import os
from pathlib import Path
import re
from statistics import median
from subprocess import check_output, run
import sys

from boru_kahin import BoruConsole
from dalga12_imaj import DATA, gpt
from dalga12_kahin import boot
from dalga31_kullanici_kahin import parola_komut
from surec_elf import derle
from surec_imaj import imajlar


def kos(w):
    derleyici = os.environ['SUREC_KAHIN_DERLEYICI']
    olcum = w / 'olcum.elf'
    derle(derleyici, 'test/kullanici/dalga50_izin_olcum.kem', olcum)

    kaynak = w / 'veri'
    kaynak.mkdir()
    icerik = b'x izin denetimi\n'
    (kaynak / 'test').write_bytes(icerik)
    ext2 = w / 'izin.img'
    with ext2.open('wb') as f:
        f.truncate(64 * 1024**2)
    run(['mke2fs', '-q', '-F', '-t', 'ext2', '-d', kaynak, ext2], check=True)
    nvme, = gpt(w / 'nvme.img', [(ext2, 0, DATA)])

    kayit = b''
    for ad, uid in (('kok', 0), ('ada', 1000)):
        tuz = sha256(ad.encode()).hexdigest()[:32].encode()
        ozet = sha256(tuz + b'olcumparola').hexdigest().encode()
        kayit += f'{ad}:{uid}:100:/ev:'.encode() + tuz + b':' + ozet + b'\n'
    u, _, sata = imajlar(w, {olcum.name: olcum.read_bytes()},
                        ek_dizinler={'sistem': {'kullanicilar': kayit}})
    satirlar = []
    with boot(w, u[0], nvme, sata, ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = BoruConsole(w, q, p, seri, acilis_cikti=b'GIRIS HAZIR\n')

        def gir(ad):
            parola_komut(c, 'giris ' + ad, 'olcumparola', f'GIRIS {ad}\n'.encode())

        gir('kok')
        c.run('bagla ext2-rw nvme0p1 /mnt/olcum')
        c.run('sahiplik 1000:100 /mnt/olcum/test')
        c.run('kip 600 /mnt/olcum/test')
        c.run('cikis', b'GIRIS HAZIR\n')

        for i in range(6):
            bir_cift = {}
            sira = ('kok', 'ada') if i % 2 == 0 else ('ada', 'kok')
            for ad in sira:
                gir(ad)

                def olc(cikti):
                    eslesme = re.fullmatch(rb'IZIN_OLCUM (\d+)\n\[olcum.elf pid=\d+ cikis=0\]\n', cikti)
                    assert eslesme, cikti
                    bir_cift[ad] = int(eslesme[1])

                c.run('calistir /ev/bin/olcum.elf /mnt/olcum/test', olc)
                c.run('cikis', b'GIRIS HAZIR\n')
            satirlar.append((bir_cift['kok'], bir_cift['ada']))
            print(f'IZIN_CIFT\t{derleyici}\t{i+1}\t{bir_cift["kok"]}\t{bir_cift["ada"]}', flush=True)
        q.call('quit')
        assert p.wait(timeout=5) == 0
    ext2.write_bytes(nvme.read())
    assert check_output(['debugfs', '-R', 'cat /test', ext2]) == icerik
    print(f'IZIN_MEDYAN\t{derleyici}\t{median(x for x, _ in satirlar)}\t'
          f'{median(y for _, y in satirlar)}\t{median(y-x for x, y in satirlar)}', flush=True)


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
