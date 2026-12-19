"""T2 için gerçek GOP ekranından sınırları belli örnek alanları oku."""
from pathlib import Path
from tempfile import TemporaryDirectory
import sys

from PIL import Image, ImageDraw, ImageChops
from bekle import bekle
from dalga12_kahin import boot
from dalga43_surec import CEKIRDEK, cekirdek_derle
from psf_kahin import screendump, font_yukle, glif_ciz
from surec_elf import derle
from surec_imaj import imajlar


def zemin():
    im = Image.new('RGB', (192, 112), 'white')
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 191, 43), '#ddeeff')
    d.rectangle((8, 8, 183, 35), 'navy')
    d.rectangle((10, 10, 181, 33), '#ffcc33')
    return im


def yazi():
    im = Image.new('RGB', (192, 112), 'white')
    ImageDraw.Draw(im).rectangle((0, 0, 191, 72), '#ddeeff')
    font = font_yukle()
    for metin, x, y, carp in [('Çay Git', 4, 4, 1), ('• Elma', 4, 20, 1), ('Abi', 4, 36, 2)]:
        for i, harf in enumerate(metin):
            bag = y == 4 and i >= 4
            maske = [0]*128
            glif_ciz(maske, 8, 16, font, 0, 0, ord(harf), 1, 0)
            for j in range(16*carp):
                for k in range(8*carp):
                    off = j//carp*8
                    if (maske[off+k//carp] or (carp == 2 and k and maske[off+(k-1)//carp])
                            or (bag and j == 15)):
                        im.putpixel((x+i*8*carp+k,y+j), (0, 0, 255 if bag else 0))
    return im


def dene(derleyici, ornek=None):
    with TemporaryDirectory(dir='build', prefix='d60-') as dizin:
        w = Path(dizin).resolve()
        elf = w/'masaustu.elf'
        derle(derleyici, Path('tests/drivers/tarayici/ekran.kem.in'), elf)
        cekirdek_derle(w, derleyici, CEKIRDEK)
        usb, nvme, sata = imajlar(w, {}, masaustu=elf.read_bytes())
        with boot(w, usb[0], nvme, sata, klavye='ps2', gop_coz=(1280, 800)) as (q, p, seri):
            def oku():
                g, h, px = screendump(q.f, w/'ekran.ppm', q.response)
                im = Image.frombytes('RGB', (g, h), px)
                return im

            try:
                im = bekle('T2 yüzeyi', oku, lambda a: a.width >= 1092 and a.getpixel((280, 250)) == (221, 238, 255),
                           sure=65, aralik=.2, surec=p)
            except AssertionError:
                print(Path(seri).read_text(encoding='utf-8', errors='replace')[-800:])
                raise
            fark = ImageChops.difference(im.crop((100,100,292,212)), zemin()).getbbox()
            assert not fark, ('zemin', fark)
            alt = im.crop((100,230,292,342))
            renkler = [0xffffff]*192*16 + [0xddeeff]*192*32 + [0xffffff]*192*64
            font = font_yukle()
            for j, sat in enumerate(('Çiçek','Mi  W','  ii')):
                for i, ch in enumerate(sat):
                    glif_ciz(renkler, 192, 112, font, i*8, j*16, ord(ch),
                             0 if j else 0x008080, 0xddeeff if j else 0xffffff)
            assert alt.tobytes() == b''.join(c.to_bytes(3, 'big') for c in renkler), 'alt ve code'
            tablo = im.crop((900,100,1092,212))
            hucre = Image.new('RGB', (192, 112), 'white')
            kalem = ImageDraw.Draw(hucre)
            for i, harf in enumerate('ABCD'):
                x, y = 64*(i%3), 22*(i//3)
                kalem.rectangle((x, y, x+63, y+21), '#ddeeff', outline='black')
                px = [0]*128
                glif_ciz(px, 8, 16, font_yukle(), 0, 0, ord(harf), 0, 0xddeeff)
                for j, renk in enumerate(px):
                    if renk == 0:
                        hucre.putpixel((x+3+j%8,y+3+j//8), (0, 0, 0))
            fark = ImageChops.difference(tablo, hucre).getbbox()
            assert not fark, ('tablo', fark)
            kaymis = im.crop((700,100,892,212))
            satirlar = [0xffffee]*(192*112)
            font = font_yukle()
            for i, ch in enumerate('DEFGHIJ'):
                glif_ciz(satirlar, 192, 112, font, 0, 16*i, ord(ch), 0, 0xffffee)
            beklenen = b''.join(c.to_bytes(3, 'big') for c in satirlar)
            assert kaymis.tobytes() == beklenen, 'kaydırma'
            ref = im.crop((500,100,692,212))
            im = im.crop((300,100,492,212))
            fark = ImageChops.difference(im, ref).getbbox()
            assert not fark, ('reftest', fark)
            fark = ImageChops.difference(im, yazi()).getbbox()
            assert not fark, ('yazı', fark, im.getpixel(fark[:2]), yazi().getpixel(fark[:2]))
            if ornek:
                alt.save(ornek)
            print(derleyici, 'T2 QMP zemin, yazı reftest ve kaydırma OK')


if __name__ == '__main__':
    dene(*sys.argv[1:])
