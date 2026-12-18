"""Dosya penceresinin görünür satırları, çift tıklaması ve silme işlemi."""
from pathlib import Path
import struct
import sys
import zlib

from bekle import bekle, tik_bekle
from boru_kahin import BoruConsole
from dalga12_fat import Fat
from dalga12_kahin import boot, fsck
from dalga33_pencere_kahin import ARKA, IC, ODAK, dugme, git, yazi
from duzenle_kahin import du_ekran, ge_girdiler, tamam
from psf_kahin import screendump
from surec_imaj import imajlar


YOL = '/ev/masa'
KOMUT = 'baslat dosyalar --pencere /ev/masa'
PNG_RENKLER = (b'\xff\x00\x00', b'\x00\xff\x00', b'\x00\x00\xff', b'\xff\xff\x00')


def renk_png():
    def parcala(ad, veri):
        return struct.pack('>I', len(veri)) + ad + veri + struct.pack('>I', zlib.crc32(ad+veri))
    return (b'\x89PNG\r\n\x1a\n' +
            parcala(b'IHDR', struct.pack('>IIBBBBB', 2, 2, 8, 2, 0, 0, 0)) +
            parcala(b'IDAT', zlib.compress(b'\0'+b''.join(PNG_RENKLER[:2]) + b'\0'+b''.join(PNG_RENKLER[2:]))) +
            parcala(b'IEND', b''))


def alan(c, x, y, w, h):
    gen, _, piksel = screendump(c.q.f, c.w/'gezgin.ppm', c.q.response)
    return b''.join(piksel[3*(gen*r+x):3*(gen*r+x+w)] for r in range(y, y+h))


def satir(c, x, y, metin, zemin, w=320):
    beklenen = bytearray(zemin * w * 16)

    def boya(sx, sy, n, renk):
        bas = 3*(sy*w+sx)
        beklenen[bas:bas+3*n] = renk*n

    yazi(boya, 0, 0, metin)
    bekle(f'Gezgin GOP {metin!r}', lambda: alan(c, x, y, w, 16),
          lambda sonuc: sonuc == beklenen, sure=9, surec=c.p)


def tikla(c, x, y, kez=1):
    git(c, x, y)
    for _ in range(kez):
        for bas in (True, False):
            dugme(c, bas)
            tik_bekle(c.tik, surec=c.p)


def kos(w):
    varsayilan = {'not.txt': b'yazi\n', 'renk.png': renk_png(), 'silinecek.txt': b'sil'}
    programlar = {ad+'.elf': (w/(ad+'.elf')).read_bytes() for ad in ('dosyalar', 'duzenle', 'goster')}
    usb, nvme, sata = imajlar(w, programlar, ek_dizinler={'masa': varsayilan})
    rows = ge_girdiler(usb[1], '/MASA')
    with boot(w, usb[0], nvme, sata, ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)
        c.run('mkdir /ev/masa/alt')
        c.run('yaz /ev/masa/alt/ic.txt icerik')
        c.run('yaz /ev/masa/alt/renk.png eski')
        c.input(KOMUT)
        satir(c, 72, 52, 'Dosyalar', ODAK)
        satir(c, 72, 74, YOL, IC)
        assert alan(c, 0, 20, 4, 4) == ARKA*16

        def y(i):
            return 92+16*i

        def gir(k, n=2):
            # İmleç, karşılaştırılan yazı bölgesinin sağında kalır.
            tikla(c, 430, y(k)+8, n)

        for i, etiket in enumerate(rows):
            satir(c, 72, y(i), etiket, ODAK if i == 0 else IC)
        satir(c, 72, y(4), 'alt/', IC)
        # İlk tam kareyi son kenar satırı da çizildikten sonra sakla.
        bekle('Gezgin alt kenarı', lambda: alan(c, 64, 311, 480, 1),
              lambda px: px == bytes.fromhex('72839a')*480, sure=9, surec=p)
        (w/'ilk.ppm').write_bytes((w/'gezgin.ppm').read_bytes())
        tikla(c, 605, y(4)+8, 2)
        satir(c, 72, 74, YOL, IC)
        gir(4)
        satir(c, 72, 74, YOL+'/alt', IC)
        satir(c, 72, y(1), 'ic.txt  6', IC)
        gir(0)
        satir(c, 72, 74, YOL, IC)

        gir(1, 1)
        satir(c, 72, y(1), rows[1], ODAK)
        gir(1)
        du_ekran(c, YOL+'/not.txt', ['yazi', ''], 0, 0)
        c.vurus('q', 'ctrl')
        satir(c, 72, 52, 'Dosyalar', ODAK)

        gir(2)
        bekle('Gezginden PNG penceresi açıldı', lambda: alan(c, 178, 76, 220, 220),
              lambda px: px == (PNG_RENKLER[0]*110 + PNG_RENKLER[1]*110)*110
                               + (PNG_RENKLER[2]*110 + PNG_RENKLER[3]*110)*110,
              sure=9, surec=p)
        c.vurus('esc')
        satir(c, 72, 52, 'Dosyalar', ODAK)

        gir(3, 1)
        # Klavye olayı fare kuyruğundaki seçimi geçmesin.
        satir(c, 72, y(3), rows[3], ODAK)
        c.vurus('delete')
        satir(c, 72, 288, 'Seçili girdiyi sil? E/H', IC)
        c.vurus('h')
        satir(c, 72, y(3), rows[3], ODAK)
        satir(c, 72, 288, '', IC)
        c.vurus('delete')
        satir(c, 72, 288, 'Seçili girdiyi sil? E/H', IC)
        c.vurus('e')
        satir(c, 72, y(3), 'alt/', IC)

        def surukle(i, x, son_y):
            git(c, 430, y(i)+8)
            dugme(c, True)
            tik_bekle(c.tik, surec=c.p)
            git(c, x, son_y)
            dugme(c, False)
            tik_bekle(c.tik, surec=c.p)

        surukle(2, 430, y(3)+8)
        satir(c, 72, 288, 'Hedef zaten var', IC)
        surukle(1, 605, y(3)+8)
        satir(c, 72, y(1), rows[1], ODAK)
        surukle(1, 430, y(3)+8)
        satir(c, 72, 288, 'Dosya taşındı', IC)
        satir(c, 72, y(2), 'alt/', IC)
        c.vurus('esc')
        tamam(c, 'dosyalar', 1)
        q.call('quit')
        assert p.wait(timeout=5) == 0

    fat = Fat(usb[1].read())
    assert fat.get('/MASA/alt/not.txt') == b'yazi\n'
    assert fat.get('/MASA/alt/renk.png') == b'eski'
    assert fat.get('/MASA/renk.png') == varsayilan['renk.png']
    assert not {'silinecek.txt', 'not.txt'}.intersection(fat.get('/MASA'))
    fsck(w, usb[1], 'gezgin-pencere')
    print('GEZGIN PENCERE OK GOP, çift tık, silme ve sürükle-bırak')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
