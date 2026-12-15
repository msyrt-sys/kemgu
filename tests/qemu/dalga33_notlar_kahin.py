"""Etiket, arama ve kalıcı ext2 kayıtlarını ayrı gözlemlerle denetle."""
import os
from pathlib import Path
import struct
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
ESKI = b'Eski\tetiket\tvakalar orman\n'
EK = b'Yeni\tetkinlik\ttarih\n'
GUNCEL = b'Yol [gezi] orman  yolu\n'


def uc_harf(metin):
    kodlar = list(map(ord, metin.replace('I', 'ı').replace('İ', 'i').lower()))
    maske = 0
    for a, b, c in zip(kodlar, kodlar[1:], kodlar[2:]):
        ozet = (a * 131 + b) * 131 + c
        maske |= 1 << ((ozet ^ (ozet >> 13)) % 61) | 1 << ((ozet >> 7) % 61)
    return maske


def dizin_verisi(satirlar, bas=0):
    veri = bytearray()
    for satir in satirlar.splitlines(keepends=True):
        a, b = 1, 1
        for bayt in satir:
            a, b = (a * 257 + bayt) % 2147483647, (b * 263 + bayt) % 2147483629
        ozet = a << 31 | b
        maske = 0
        for alan in satir.decode().rstrip('\n').split('\t'):
            maske |= uc_harf(alan)
        n = len(satir)
        imza = ((bas * 257 + n) * 257 + ozet) ^ maske ^ 0x4E4F5431
        veri.extend(struct.pack('<5Q', bas, n, ozet, maske, imza))
        bas += n
    return veri


def ext2_oku(imaj, yol):
    return subprocess.check_output(['debugfs', '-R', f'cat {yol}', imaj], stderr=subprocess.DEVNULL)


def degistir(imaj, yol, kaynak, baytlar):
    kaynak.write_bytes(baytlar)
    for komut in (f'rm {yol}', f'write {kaynak} {yol}'):
        subprocess.run(['debugfs', '-w', '-R', komut, imaj], check=True, capture_output=True)
    assert ext2_oku(imaj, yol) == baytlar


def kos(w):
    elf = w / 'notlar.elf'
    derle(Path(os.environ['SUREC_KAHIN_DERLEYICI']), Path('test/kullanici/notlar.kem'), elf)
    dosyalar = w / 'defter-kok'
    (dosyalar / 'defter').mkdir(parents=True)
    (dosyalar / 'bozuk').mkdir()
    (dosyalar / 'bozuk' / '.notlar.tsv').write_bytes(b'Yarim\tokul\tsonu eksik')
    (dosyalar / 'eski').mkdir()
    (dosyalar / 'eski' / '.notlar.tsv').write_bytes(ESKI)
    (dosyalar / 'ayni').mkdir()
    defter = dosyalar / 'ayni' / '.notlar.tsv'
    defter.write_bytes(ESKI)
    os.link(defter, defter.with_suffix('.idx'))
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
        program(c, 'notlar', 'notlar ara okul', BIR.encode())
        program(c, 'notlar', 'notlar ara sinav', b'', 1)
        program(c, 'notlar', 'notlar ekle Eksik okul',
                b'HATA notlar ekle <baslik> <etiket> <metin> | listele [--markdown] [etiket] | ara <metin>\n', 2)
        c.run('cd /mnt/not/bozuk')
        program(c, 'notlar', 'notlar listele', b'HATA not satiri bozuk\n', 3)
        c.run('cd /mnt/not/eski')
        program(c, 'notlar', 'notlar ara orman', b'Eski [etiket] vakalar orman\n')
        program(c, 'notlar', 'notlar ekle Yeni etkinlik tarih', b'')
        program(c, 'notlar', 'notlar ara tarih', b'Yeni [etkinlik] tarih\n')
        program(c, 'notlar', 'notlar ara orman', b'Eski [etiket] vakalar orman\n')
        c.run('cd /mnt/not/ayni')
        program(c, 'notlar', 'notlar ekle Yeni etkinlik tarih', b'')
        program(c, 'notlar', 'notlar ara tarih', b'Yeni [etkinlik] tarih\n')
        c.run('sync')
        c.shutdown()

    ext2.write_bytes(nvme.read())
    sonuc = ext2_oku(ext2, '/defter/.notlar.tsv')
    assert sonuc == KAYITLAR, (sonuc, KAYITLAR)
    dizin = bytearray(ext2_oku(ext2, '/defter/.notlar.idx'))
    assert dizin == dizin_verisi(KAYITLAR)
    assert ext2_oku(ext2, '/eski/.notlar.idx') == dizin_verisi(EK, len(ESKI))
    assert ext2_oku(ext2, '/ayni/.notlar.idx') == ext2_oku(ext2, '/ayni/.notlar.tsv') == ESKI + EK
    aranan = uc_harf('orman')
    assert (struct.unpack_from('<Q', dizin, 40 + 24)[0] & aranan) != aranan
    dizin[32] ^= 1
    degistir(ext2, '/defter/.notlar.idx', w / 'bozuk.idx', dizin)
    guncel = KAYITLAR.replace('ağaç yolu'.encode(), b'orman  yolu')
    assert len(guncel) == len(KAYITLAR)
    degistir(ext2, '/defter/.notlar.tsv', w / 'guncel.tsv', guncel)
    subprocess.run(['e2fsck', '-fn', ext2], check=True)
    nvme, = gpt(w / 'notlar-eskimis.img', [(ext2, 0, DATA)], bolum_sektor=8192)
    with boot(w, usb[0], nvme, sata, **secenek) as (q, p, seri):
        c = BicimConsole(w, q, p, seri)
        c.run('bagla ext2 nvme0p1 /mnt/not')
        c.run('cd /mnt/not/defter')
        program(c, 'notlar', 'notlar listele', BIR.encode() + GUNCEL)
        program(c, 'notlar', 'notlar ara ağaç', BIR.encode())
        program(c, 'notlar', 'notlar ara orman', GUNCEL)
        program(c, 'notlar', 'notlar ekle Salt okul hayir', b'HATA not defteri yazilamadi\n', 3)
        c.shutdown()
    assert nvme.read() == ext2.read_bytes()
    print('NOTLAR OK Türkçe arama, kalıcı dizin, eski ve bozuk kayıt, salt okunur ext2', flush=True)


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
