"""Okuyucu T5 QMP piksel, yerel sunucu ve FAT sınamaları."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from PIL import Image
from dalga42_masaustu_kahin import tus_vur
from dalga43_tarayici import kos
from dalga62 import Sunucu as Temel, yazi, dogrula, kaydet


class Sunucu(Temel):
    def do_GET(self):
        if self.path == '/kutu':
            return self.yanit("<p>Baş</p><div style='width:112px;margin:4px;padding:6px;"
                              "border:2px dashed blue;color:red;background-color:yellow;"
                              "font-size:32px;text-align:center'>Çay</div>"
                              "<div style='width:112px;margin:4px;padding:6px;border-width:2px;"
                              "border-color:green;border-style:solid;text-align:right'>Son</div>")
        return super().do_GET()


def kutu(c, git, satir, acik, web, yabanci, ornek):
    git('https://dalga39.test/kutu')
    _, ppm = satir(3, 'Baş', on=0, arka=0xffffff)
    im = Image.new('RGB', (144, 96), 'white')
    for y, boy, renk, zemin in [(4, 48, 'blue', 'yellow'), (56, 32, 'green', 'white')]:
        im.paste(zemin, (4, y, 132, y+boy))
        for dikey in (True, False):
            n = boy if dikey else 128
            for i in range(0, n, 12 if y == 4 else n):
                son = min(i+6, n) if y == 4 else n
                if dikey:
                    for x in (4, 130):
                        im.paste(renk, (x, y+i, x+2, y+son))
                else:
                    for yuk in (y, y+boy-2):
                        im.paste(renk, (4+i, yuk, 4+son, yuk+2))
    yazi(im, 12+(112-48)//2, 12, 'Çay', olcek=2, on=0xff0000, arka=0xffff00)
    yazi(im, 12+112-24, 64, 'Son')
    tam = Image.new('RGB', (144, 112), 'white')
    yazi(tam, 0, 0, 'Baş')
    tam.paste(im, (0, 16))
    dogrula(ppm, tam, ornek)


def dene(derleyici, kip, ornek=None):
    with TemporaryDirectory(dir='build', prefix='ok63-') as td:
        sinama = {'kutu': kutu}[kip]
        ayar = {}
        kos(Path(td).resolve(), derleyici, Path('test/kullanici/masaustu.kem'), ornek,
            sunucu_sinifi=Sunucu, sinama=sinama, menu=b'okuyucu', **ayar)
        print('T5 QEMU', derleyici, kip, 'OK', flush=True)


if __name__ == '__main__':
    dene(*sys.argv[1:])
