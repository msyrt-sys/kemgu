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
        if self.path == '/sira':
            return self.yanit(
                "<p>Odak</p><form action='/son'><input name=q tabindex=2>"
                "<button tabindex=-1>Dur</button><button tabindex=1>Git</button></form>"
                "<div style='height:16px;overflow:auto'><p>Üst</p><a href='/son'>Son</a></div>")
        if self.path == '/alan':
            return self.yanit(
                "<p>Seçim</p><form action='/son?eski' method=get><input name=q value='Ş +'>"
                "<input name=x type=checkbox><input name=r type=radio value=a checked>"
                "<input name=r type=radio value=b><select name=s><option>A</option>"
                "<option disabled>K</option><option value='&amp;'>B</option></select>"
                "<button type=button name=y>Dur</button><button name=g value=1>Git</button></form>")
        if self.path.startswith('/son?'):
            return self.yanit('<p>Alındı</p>')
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


def alan(c, git, satir, acik, web, yabanci, ornek):
    from urllib.parse import urlencode
    git('https://dalga39.test/alan')
    im = Image.new('RGB', (320, 32), 'white')
    yazi(im, 0, 0, 'Seçim')
    yazi(im, 0, 16, '[Ş +][_][x][_][A][Dur][Git]')
    ekran(c, satir, 'Seçim', im)
    for k in ('tab', 'a', 'tab', 'spc', 'tab', 'tab', 'spc', 'tab', 'down', 'tab', 'ret', 'tab'):
        tus_vur(c, k)
    tus_vur(c, 'esc')
    yazi(im, 0, 16, '[Ş +a][x][_][x][B][Dur][Git]')
    ekran(c, satir, 'Seçim', im, ornek)
    assert web.ziyaretler == ['/alan']
    tus_vur(c, 'tab', 'shift')
    tus_vur(c, 'spc')
    satir(3, 'Alındı', on=0, arka=0xffffff)
    beklenen = urlencode(dict(q='Ş +a', x='on', r='b', s='&', g='1'))
    assert web.ziyaretler == ['/alan', '/son?'+beklenen], web.ziyaretler
    assert not acik.ziyaretler and not yabanci.ziyaretler


def odak(c, git, satir, acik, web, yabanci, ornek):
    git('https://dalga39.test/sira')

    def halka(alanlar, x, y, gen, kaydi=False, dosya=None):
        im = Image.new('RGB', (136, 48), 'white')
        yazi(im, 0, 0, 'Odak')
        yazi(im, 0, 16, alanlar)
        yazi(im, 0, 32, 'Son' if kaydi else 'Üst', on=255 if kaydi else 0)
        if gen:
            ImageDraw.Draw(im).rectangle((x, y, x+gen-1, y+15), outline='#285482')
        ekran(c, satir, 'Odak', im, dosya)

    halka('[][Dur][Git]', 0, 0, 0)
    tus_vur(c, 'tab')
    halka('[][Dur]{Git}', 56, 16, 40, dosya=ornek)
    tus_vur(c, 'tab')
    halka('{|}[Dur][Git]', 0, 16, 24)
    tus_vur(c, 'tab')
    halka('[][Dur][Git]', 0, 32, 24, True)
    tus_vur(c, 'tab', 'shift')
    halka('{|}[Dur][Git]', 0, 16, 24)
    tus_vur(c, 'a')
    tus_vur(c, 'tab', 'shift')
    halka('[a][Dur]{Git}', 64, 16, 40)
    tus_vur(c, 'ret')
    satir(3, 'Alındı', on=0, arka=0xffffff)
    assert web.ziyaretler == ['/sira', '/son?q=a'], web.ziyaretler
    assert not acik.ziyaretler and not yabanci.ziyaretler


def dene(derleyici, kip, ornek=None):
    with TemporaryDirectory(dir='build', prefix='t6-') as td:
        kos(Path(td).resolve(), derleyici, Path('test/kullanici/masaustu.kem'), ornek,
            sunucu_sinifi=Sunucu, sinama={'duzen': duzen, 'alan': alan, 'odak': odak}[kip], menu=b'okuyucu')
        print('T6 QEMU', derleyici, kip, 'OK', flush=True)


if __name__ == '__main__':
    dene(*sys.argv[1:])
