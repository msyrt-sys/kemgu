"""T2 için gerçek GOP ekranından sınırları belli örnek alanları oku."""
from pathlib import Path
from tempfile import TemporaryDirectory
import sys

from PIL import Image, ImageDraw, ImageChops
from bekle import bekle
from dalga12_kahin import boot
from dalga43_surec import CEKIRDEK, cekirdek_derle
from psf_kahin import screendump
from surec_elf import derle
from surec_imaj import imajlar


def zemin():
    im = Image.new('RGB', (192, 112), 'white')
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 191, 43), '#ddeeff')
    d.rectangle((8, 8, 183, 35), 'navy')
    d.rectangle((10, 10, 181, 33), '#ffcc33')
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
                return im.crop((100, 100, 292, 212))

            try:
                im = bekle('T2 yüzeyi', oku, lambda a: a.getpixel((12, 12)) == (255, 204, 51),
                           sure=65, aralik=.2, surec=p)
            except AssertionError:
                print(Path(seri).read_text(encoding='utf-8', errors='replace')[-800:])
                raise
            fark = ImageChops.difference(im, zemin()).getbbox()
            assert not fark, ('zemin', fark)
            if ornek:
                im.save(ornek)
            print(derleyici, 'T2 QMP zemin OK')


if __name__ == '__main__':
    dene(*sys.argv[1:])
