"""T6 için yerel sayfalar ve bağımsız QMP piksel karşılaştırması."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from PIL import Image, ImageDraw

from bekle import bekle
from dalga42_masaustu_kahin import tus_vur
from dalga43_tarayici import kos
from dalga62 import Sunucu as Temel, yazi, kaydet


class Sunucu(Temel):
    def do_GET(self):
        if self.path == '/duzen':
            return self.yanit(
                "<p>Düzen</p><div style='display:flex;width:144px'>"
                "<span style='background-color:yellow;width:48px'>Sol</span>"
                "<div style='background-color:#00ffff'>Orta</div><div>Son</div></div>"
                "<div style='position:relative;left:8px;top:2px;height:32px'>A"
                "<span style='position:absolute;left:24px;top:8px'>B</span></div>"
                "<div style='height:8px;overflow:hidden'>Kes</div>"
                "<div style='height:16px;overflow:auto'><p>Bir</p><p>İki</p></div><p>Alt</p>")
        return super().do_GET()


def ekran(c, satir, ad, im, ornek=None):
    def ayni():
        _, ppm = satir(3, ad, on=0, arka=0xffffff)
        with Image.open(ppm) as ekran:
            bolge = ekran.crop((88, 148, 88+im.width, 148+im.height))
            if bolge.tobytes() == im.tobytes():
                return ppm
            bolge.save(c.w / 'fark.png')
            im.save(c.w / 'beklenen.png')
        return None

    kaydet(bekle('T6 piksel '+ad, ayni, sure=15, surec=c.p), ornek)


def duzen(c, git, satir, acik, web, yabanci, ornek):
    git('https://dalga39.test/duzen')
    im = Image.new('RGB', (168, 112), 'white')
    yazi(im, 0, 0, 'Düzen')
    im.paste('yellow', (0, 16, 48, 32))
    im.paste('#00ffff', (48, 16, 96, 32))
    yazi(im, 0, 16, 'Sol', arka=0xffff00)
    yazi(im, 48, 16, 'Orta', arka=0x00ffff)
    yazi(im, 96, 16, 'Son')
    yazi(im, 8, 34, 'A')
    yazi(im, 32, 42, 'B')
    kes = Image.new('RGB', (24, 16), 'white')
    yazi(kes, 0, 0, 'Kes')
    im.paste(kes.crop((0, 0, 24, 8)), (0, 64))
    yazi(im, 0, 72, 'Bir')
    yazi(im, 0, 88, 'Alt')
    ekran(c, satir, 'Düzen', im)
    tus_vur(c, 'down')
    yazi(im, 0, 72, 'İki')
    ekran(c, satir, 'Düzen', im, ornek)
    tus_vur(c, 'up')
    yazi(im, 0, 72, 'Bir')
    ekran(c, satir, 'Düzen', im)


def dene(derleyici, kip, ornek=None):
    with TemporaryDirectory(dir='build', prefix='t6-') as td:
        kos(Path(td).resolve(), derleyici, Path('test/kullanici/masaustu.kem'), ornek,
            sunucu_sinifi=Sunucu, sinama={'duzen': duzen}[kip], menu=b'okuyucu')
        print('T6 QEMU', derleyici, kip, 'OK', flush=True)


if __name__ == '__main__':
    dene(*sys.argv[1:])
