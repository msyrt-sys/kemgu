"""Konuk BMP/PNG çıkışının piksel ve boyutlarını Python ile karşılaştırır."""
import os
from pathlib import Path
import struct
import sys
import zlib

from boru_kahin import BoruConsole
from dalga12_fat import Fat
from dalga12_kahin import boot
from dalga31_png_kahin import GEN, YUK, IMZA, kaynak_piksel, png
from surec_elf import derle
from surec_imaj import imajlar


def oku_bmp(b):
    assert b[:2] == b'BM'
    assert struct.unpack_from('<I', b, 2)[0] == len(b)
    o, = struct.unpack_from('<I', b, 10)
    g, h, duzlem, bpp, tur = struct.unpack_from('<iiHHI', b, 18)
    assert (duzlem, bpp, tur) == (1, 24, 0) and h < 0
    adim = (g * 3 + 3) & ~3
    satir = [b[o + y * adim:o + y * adim + g * 3] for y in range(-h)]
    return g, -h, [tuple(s[x:x+3][::-1]) for s in satir for x in range(0, len(s), 3)]


def oku_png(b):
    assert b.startswith(IMZA)
    g, h, derinlik, tur, yontem, filtre, gecis = struct.unpack_from('>IIBBBBB', b, 16)
    assert (derinlik, tur, yontem, filtre, gecis) == (8, 6, 0, 0, 0)
    pos, akis = len(IMZA), bytearray()
    while pos < len(b):
        n, = struct.unpack_from('>I', b, pos)
        parca = b[pos+4:pos+8+n]
        assert zlib.crc32(parca) == struct.unpack_from('>I', b, pos+8+n)[0]
        if parca[:4] == b'IDAT':
            akis.extend(parca[4:])
        pos += n + 12
    ham = zlib.decompress(akis)
    n = 4*g+1
    assert len(ham) == h*n
    assert not any(ham[y*n] for y in range(h))
    return g, h, [tuple(ham[y*n+1+4*x:y*n+5+4*x]) for y in range(h) for x in range(g)]


def kos(w):
    elf = w / 'resim.elf'
    derle(os.environ['SUREC_KAHIN_DERLEYICI'], Path('test/kullanici/resim.kem'), elf)
    u, n, s = imajlar(w, {elf.name: elf.read_bytes()}, dosyalar={
        'alfa.png': png(4)[0], 'buyuk.png': png(4, gen=160, yuk=130)[0]})
    with boot(w, u[0], n, s, ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)
        c.run('cd /ev/veri')
        c.run('resim kucult 19 12 alfa.png kucuk.bmp', b'[resim.elf pid=1 cikis=0]\n')
        c.run('resim kirp 3 4 9 7 alfa.png kesit.png', b'[resim.elf pid=2 cikis=0]\n')
        c.run('resim kirp 1 1 2 3 kucuk.bmp bmp.png', b'[resim.elf pid=3 cikis=0]\n')
        c.run('resim kucult 150 120 buyuk.png akis.png', b'[resim.elf pid=4 cikis=0]\n')
        c.run('resim kirp 40 15 9 7 alfa.png yok.png', b'HATA kirpma siniri\n[resim.elf pid=5 cikis=2]\n')
        c.run('cat yok.png', b'HATA bulunamadi\n')
        c.run('sync')
    fat = Fat(u[1].read())
    bek_rgb = []
    for y in range(12):
        for x in range(19):
            *rgb, alfa = kaynak_piksel(x * GEN // 19, y * YUK // 12, 4)
            bek_rgb.append(tuple((v * alfa + 127) // 255 for v in rgb))
    assert oku_bmp(fat.get('/VERI/kucuk.bmp')) == (19, 12, bek_rgb)
    bek_rgba = [kaynak_piksel(x, y, 4) for y in range(4, 11) for x in range(3, 12)]
    assert oku_png(fat.get('/VERI/kesit.png')) == (9, 7, bek_rgba)
    assert oku_png(fat.get('/VERI/bmp.png')) == (2, 3, [(*bek_rgb[y * 19 + x], 255)
                                                        for y in range(1, 4) for x in range(1, 3)])
    buyuk = fat.get('/VERI/akis.png')
    assert len(buyuk) > 65536
    assert oku_png(buyuk) == (150, 120, [kaynak_piksel(x * 160 // 150, y * 130 // 120, 4)
                                       for y in range(120) for x in range(150)])
    print('Kırpma, küçültme, RGBA koruması ve iki bloklu PNG çıktısı baytları doğrulandı')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
