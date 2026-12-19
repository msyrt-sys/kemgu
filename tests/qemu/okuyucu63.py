"""Okuyucu T5 QMP piksel, yerel sunucu ve FAT sınamaları."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from PIL import Image
from dalga42_masaustu_kahin import tus_vur
from dalga43_tarayici import kos
from dalga62 import Sunucu as Temel, yazi, dogrula, kaydet


DOSYA = bytes(range(256)) * 256


class Sunucu(Temel):
    def do_GET(self):
        if self.path.startswith('/ek/'):
            ad = self.path[4:]
            self.server.ziyaretler.append(ad)
            self.send_response(200)
            self.send_header('Content-Type', 'application/octet-stream')
            isim = '../sahte.txt' if ad == 'kotu' else ad
            self.send_header('Content-Disposition', f'attachment; filename="{isim}"')
            self.send_header('Content-Length', str(len(DOSYA) + (ad == 'buyuk')))
            self.end_headers()
            if ad == 'iptal.bin':
                self.wfile.write(DOSYA[:512])
                self.wfile.flush()
                self.server.dur.wait(40)
            elif ad != 'buyuk':
                self.wfile.write(DOSYA)
            return
        if self.path.startswith('/bellek/'):
            ad = self.path.split('/')[-1]
            etiket = self.headers.get('If-None-Match')
            self.server.ziyaretler.append((ad, etiket))
            degismedi = ad == 'D' and etiket == '"V1"'
            veri = b'' if degismedi else f'<p>Sayfa {ad}</p>'.encode()
            self.send_response(304 if degismedi else 200)
            self.send_header('Content-Type', 'text/html')
            self.send_header('Content-Length', str(len(veri)))
            ilke = {'D': 'max-age=0', 'E': 'no-store, max-age=3600'}
            self.send_header('Cache-Control', ilke.get(ad, 'max-age=3600'))
            if ad in ('D', 'E'):
                self.send_header('ETag', '"V1"')
            self.end_headers()
            self.wfile.write(veri)
            return
        if self.path == '/uzun':
            return self.yanit(''.join(f'<p>Konu {j}</p>' for j in range(28)))
        if self.path in ('/bir', '/iki'):
            return self.yanit('<p>İlk</p>' if self.path == '/bir' else '<p>Diğer</p>')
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


def sekme(c, git, satir, acik, web, yabanci, ornek):
    def oku(metin):
        return satir(3, metin, on=0, arka=0xffffff)

    git('https://dalga39.test/bir')
    oku('İlk')
    git('https://dalga39.test/uzun')
    oku('Konu 0')
    tus_vur(c, 'down')
    oku('Konu 1')
    tus_vur(c, 't', 'ctrl')
    satir(0, 'Sekme 2 ', arka=0x285482)
    git('https://dalga39.test/iki')
    oku('Diğer')
    tus_vur(c, 'tab', 'ctrl')
    _, ppm = oku('Konu 1')
    kaydet(ppm, ornek)
    assert web.ziyaretler == ['/bir', '/uzun', '/iki'], web.ziyaretler
    tus_vur(c, 'left', 'alt')
    oku('İlk')
    tus_vur(c, 'w', 'ctrl')
    oku('Diğer')
    for no in (1, 3, 4, 5, 6, 7, 8):
        tus_vur(c, 't', 'ctrl')
        satir(0, f'Sekme {no} ', arka=0x285482)
    tus_vur(c, 't', 'ctrl')
    satir(2, 'Sekme sınırı 8')
    tus_vur(c, 'tab', 'ctrl')
    satir(0, 'Sekme 1 ', arka=0x285482)
    tus_vur(c, 'tab', 'ctrl')
    oku('Diğer')


def onbellek(c, git, satir, acik, web, yabanci, ornek):
    # A ve B dolu iken A okununca C için B çıkar. D eskidir, E saklanmaz.
    for ad in 'ABACABDEDE':
        git('https://dalga39.test/bellek/' + ad)
        _, ppm = satir(3, 'Sayfa ' + ad, on=0, arka=0xffffff, sure=35)
    assert web.ziyaretler == [(x, None) for x in 'ABCBDE'] + [
        ('D', '"V1"'), ('E', None)], web.ziyaretler
    kaydet(ppm, ornek)


def indir(c, git, satir, acik, web, yabanci, ornek):
    git('http://dalga39.test/ek/iptal.bin')
    _, ppm = satir(2, 'İndiriliyor 512 bayt  Esc iptal', sure=30)
    kaydet(ppm, ornek)
    tus_vur(c, 'esc')
    acik.dur.set()
    satir(2, 'İndirme iptal edildi')
    git('https://dalga39.test/ek/buyuk')
    satir(2, 'İndirme 64 KiB sınırını aşıyor', sure=30)
    for ad in ('kotu', 'ret.bin', 'ornek.bin', 'eski.txt'):
        git('http://dalga39.test/ek/' + ad)
        dosya = 'indirme.bin' if ad == 'kotu' else ad
        satir(2, 'Enter kaydet  Esc iptal  /ev/' + dosya, sure=45)
        if ad == 'ret.bin':
            tus_vur(c, 'esc')
            satir(2, 'İndirme iptal edildi')
            continue
        tus_vur(c, 'ret')
        satir(2, 'Bu adda dosya zaten var' if ad == 'eski.txt' else 'İndirme /ev altına kaydedildi')


def dosya_denetle(fat):
    assert fat.get('/ornek.bin') == DOSYA
    assert fat.get('/indirme.bin') == DOSYA
    assert fat.get('/eski.txt') == b'koru'
    assert not {'iptal.bin', 'ret.bin', 'buyuk', 'sahte.txt'} & set(fat.directory(fat.root))


def dene(derleyici, kip, ornek=None):
    with TemporaryDirectory(dir='build', prefix='ok63-') as td:
        sinama = {'kutu': kutu, 'sekme': sekme, 'onbellek': onbellek, 'indir': indir}[kip]
        ayar = {}
        if kip == 'indir':
            ayar = dict(disk_denetle=dosya_denetle, ek_dizinler={'': {'eski.txt': b'koru'}})
        kos(Path(td).resolve(), derleyici, Path('test/kullanici/masaustu.kem'), ornek,
            sunucu_sinifi=Sunucu, sinama=sinama, menu=b'okuyucu', **ayar)
        print('T5 QEMU', derleyici, kip, 'OK', flush=True)


if __name__ == '__main__':
    dene(*sys.argv[1:])
