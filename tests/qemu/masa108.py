"""İmzalı PXE, yeniden bağlanabilen seri uç ve salt okunur aygıt sayaçları."""
import argparse
from contextlib import contextmanager
from time import monotonic
from functools import lru_cache
from io import BytesIO
from unittest.mock import patch
from pathlib import Path
import os
import socket
import subprocess
from tempfile import TemporaryDirectory

from pxe107 import konuk, sizinti
from masa_soket import Qmp, qmp_baglan
from seri257 import YankiliHat
from PIL import Image
import gorunum139 as r
from masa_model139 import PID, fiziksel, sahne, yaz, rgb as renk
from masa_ozet import ozetler
from masa_temel import alan
from yuk.pxe107 import desen
from dalga76 import ekran
from yuk import masa108
from yuk.masa108 import kos, baglan
from yuk.uzun107 import olc, hizmet_ac, hizmet_kapat, tekrar, istek


@contextmanager
def seri(d, cmd, unix):
    yol = str(d/'seri.sock')
    with (d/'qemu.log').open('wb') as cikti, (d/'seri.jsonl').open('w', encoding='utf-8') as log:
        p = subprocess.Popen(['qemu-system-x86_64', *cmd, '-S',
                              '-serial', f'unix:{yol},server=on,wait=off',
                              '-qmp', f'unix:{d}/qmp.sock,server=on,wait=off'],
                             stdout=cikti, stderr=subprocess.STDOUT)
        try:
            with qmp_baglan(d/'qmp.sock', p) as b, b.makefile('rwb', buffering=0) as f:
                q = Qmp(f, f)
                with baglan('unix:'+yol, log) as hat:
                    s = YankiliHat(hat, p, q.call)
                    s.goruntu = lambda g, h: ekran(q, d, g, h)
                    yield q, s
        finally:
            if p.poll() is None:
                p.kill()
            p.wait()


def kopar(s):
    with socket.socket(fileno=os.dup(s.seri.fd)) as uc:
        uc.shutdown(socket.SHUT_RDWR)


def kesinti(s, adres):
    pid = hizmet_ac(s)
    istek(adres)
    kopar(s)
    r = tekrar(lambda: olc(s, pid))
    assert s.kopma == 1 and r['soket'] == 1
    istek(adres)
    hizmet_kapat(s, pid)
    print('107 aynı dinleyiciye iki istek, bir kopma OK')
    # Yarım kalan masaüstü turunu, iki dosya yaratıldıktan sonra kes.
    komut = s.komut

    def kes(satir, **kw):
        if satir == 'cat /ram/b':
            s.komut = komut
            kopar(s)
        return komut(satir, **kw)
    s.komut = kes


@lru_cache(maxsize=204)
def yuzde(etiket, n):
    metin = f'{etiket} {n}%'
    im = Image.new('RGB', (8*len(metin), 16), renk(r.IC))
    yaz(im, 0, 0, metin)
    return metin, im.tobytes()


def liste_hedef(hedef, asil, boy, p):
    # Liste özeti PID başlığından yukarıda. Canlı yüzdeyi yalnız 0..100
    # veya ilk örnekten önceki "--" glifleri eksiksiz eşleşirse kabul et.
    _, x, y, _, _ = p
    im = Image.frombytes('RGB', boy, hedef)
    for etiket, sol in (('CPU', x+8), ('C0', x+104)):
        for n in ('--', *range(101)):
            metin, veri = yuzde(etiket, n)
            if alan(asil, sol, y+64, len(metin)*8, 16, boy[0]) == veri:
                yaz(im, sol, y+64, metin)
                break
        else:
            return None
    return im.tobytes()


class Masa139(masa108.Masa):
    """Aynı seri turu hem bağımsız PSF modeline hem QMP çıktısına bağla."""

    def __init__(self, s, gen, yuk):
        super().__init__(s, gen, yuk)
        self.z = 2 if gen == 1920 else 1
        self.boy = gen//self.z, yuk//self.z//16*16
        self.fareli = False

    def resim_hazir(self, asil, p):
        _, x, y, w, h = p
        en, boy = (w-16)*self.z, (h-96)*self.z
        with Image.open(BytesIO(desen())) as png:
            resim = png.resize((en, boy), Image.Resampling.NEAREST).tobytes()
        return alan(asil, (x+8)*self.z, (y+64)*self.z, en, boy, self.gen) == resim

    def kare(self, ad, p, liste, hedef, veri):
        if veri is None:
            veri = masa108.komut(self.s, 'ekran ozet liste' if liste else 'ekran ozet')
        gelen = [v for v in veri.splitlines() if v.startswith(b'EKRAN OZET')]
        asil = self.s.goruntu(self.gen, self.yuk)
        if liste and self.z == 1:
            hedef = liste_hedef(hedef, asil, self.boy, p)
            assert hedef is not None, (ad, 'CPU')
        for kaynak, rgb in (('PSF', hedef), ('QMP', asil)):
            kesit = ozetler(rgb, self.gen, self.yuk, p, liste=liste)
            if gelen != kesit:
                raise ValueError(f'{ad} {kaynak} ekran farkı {gelen!r}, beklenen {kesit!r}')
        return asil, gelen

    def denetle(self, ad, p=masa108.ILK, baslik='', metin='', sec=False, karsit=False,
                imlec=False, sagda=False, veri=None):
        liste = p == masa108.GOREV
        if p in (masa108.ILK, masa108.IKI, masa108.GOREV, masa108.AYAR, masa108.RESIM):
            p = r.pencere(*self.boy, p[0])
        no, x, y, w, h = p
        adim = baslik or f'Terminal {no}'
        im = sahne(self.boy, p, adim, sagda=sagda, imlec=imlec or not self.fareli)
        if karsit:
            im = karsit_tema(im)
        hedef = fiziksel(im, self.gen, self.yuk).tobytes()
        asil, gelen = self.kare(ad, p, liste, hedef, veri)

        # Özetler araç çubuğunda sona erer. Uygulama içeriğini ayrıca ölç.
        def bolge(veri, u, v, en, boy):
            return alan(veri, u*self.z, v*self.z, en*self.z, boy*self.z, self.gen)

        def hucre(u, v, yazi, arka=r.IC, on=r.ON):
            ornek = Image.new('RGB', (len(yazi)*8, 16), renk(arka))
            yaz(ornek, 0, 0, yazi, on)
            olcekli = ornek.resize((ornek.width*self.z, 16*self.z), Image.Resampling.NEAREST)
            assert bolge(asil, u, v, ornek.width, 16) == olcekli.tobytes(), (ad, yazi, u, v)

        for yer in [(x, y, 160, 56)] + ([(x+8, y+96, len(PID)*8, 16)] if liste else []):
            assert bolge(asil, *yer) == bolge(hedef, *yer), (ad, yer)
        def icerik():
            if adim == 'Dosyalar':
                hucre(x+8, y+64, 'Diskler', r.ALT)
                hucre(x+168, y+64, '/ram', r.ALT)
                hucre(x+168, y+80, metin, r.SECIM if sec else r.IC, r.BEYAZ if sec else r.ON)
            elif adim == 'Düzenle':
                if metin:
                    hucre(x+64, y+64, metin)
                hucre(x+64+len(metin)*8, y+64, ' ', r.ODAK)
            elif adim == 'Görüntüleyici':
                assert self.resim_hazir(asil, p), ad
            elif adim == 'Ayarlar':
                hucre(x+16, y+68, 'Yazı', r.SECIM, r.BEYAZ)
                hucre(x+248, y+92, 'Karşıt' if karsit else 'Normal',
                      0 if karsit else r.IC, r.BEYAZ if karsit else r.ON)
            elif ad == 'Komut':
                hucre(x+8, y+64, '> '+metin)
                hucre(x+8, y+80, 'ok')

        # Başlık çizilmişken içerik bir kare geride olabilir. Komut satırı da
        # ancak komut bitince ayraçsız çizilir. İçerik uyana dek kareyi tazele.
        son = monotonic()+15
        while True:
            try:
                icerik()
                break
            except AssertionError:
                if monotonic() > son:
                    raise
            asil, gelen = self.kare(ad, p, liste, hedef, veri)
        ortak = gelen
        if liste and self.z == 1:
            # Canlı CPU ve C0 yüzdeleri iki makinede eşzamanlı değildir.
            # liste_hedef glifleri, kare ise canlı özetin tamamını doğruladı.
            # Eşlik karşılaştırmasında yalnız iki sayıyı ve yüzde işaretini
            # ortak zemine döndür. Etiketler ve geri kalan pikseller kalır.
            sabit = bytearray(asil)
            for satir in range(y+64, y+80):
                for sol in (x+8+4*8, x+104+3*8):
                    i = 3*(satir*self.gen+sol)
                    sabit[i:i+4*8*3] = hedef[i:i+4*8*3]
            ortak = ozetler(sabit, self.gen, self.yuk, p, liste=True)
        self.kareler.append((ad, ortak))
        self.adim += 1
        print(ad, *[v.decode() for v in gelen], sep='\n', flush=True)

    def fare(self, x, y, a=None, b=None):
        z = self.z
        u, v = (x, y) if a is None else (a, b)
        super().fare(x*z, y*z, u*z, v*z)

    def pencere(self, fare):
        self.fareli = fare
        gen, yuk = self.boy
        g, h = gen//2, yuk-24
        _, x, y, en, boy = r.pencere(*self.boy, 2)
        sol, sag = (2, 0, 0, g, h), (2, g, 0, g, h)
        if fare:
            self.fare(40, h+12)
            self.fare(44, h-8-8*26-6+13)
        else:
            self.ac(0)
        self.denetle('Fare' if fare else 'Klavye', masa108.IKI)
        if fare:
            v = min(y+48, h-boy)
            self.fare(x+40, y+10, x+144, v+10)
            self.denetle('Taşı', (2, x+104, v, en, boy))
            self.fare(x+144, v+10, 0, 200)
        else:
            self.tus(333, 4)
            self.denetle('Taşı', (2, x+8, y, en, boy))
            self.birlesik(347, 331, 0)
        self.denetle('Sol yarı', sol, imlec=not fare)
        if fare:
            self.fare(140, 10, gen-1, 200)
        else:
            self.birlesik(347, 333, 0)
        self.denetle('Sağ yarı', sag)
        for x, p in ((110, masa108.ILK), (304, sag)):
            if fare:
                self.fare(x, h+12)
            else:
                self.birlesik(56, 15, 4)
            self.denetle('Odak', p, sagda=p == masa108.ILK)
        if fare:
            self.fare(gen-41, 10)
        else:
            self.tus(15)
            self.tus(28)
        self.denetle('Küçült')
        if fare:
            self.fare(304, h+12)
        else:
            self.birlesik(56, 15, 4)
        self.denetle('Geri getir', sag)
        if fare:
            self.fare(gen-14, 10)
            self.denetle('Fare kapandı')
        else:
            self.kapat('Klavye')


def karsit_tema(im):
    from PIL import ImageChops
    sonuc = im.copy()
    # Simgeleri koru. Duvarın her renk şeridi siyah olur.
    esleme = {r.IC: 0, r.KENAR: r.BEYAZ, r.PASIF: 0x303030, r.ON: r.BEYAZ,
              r.ALT: 0x111111, r.PNC_ODAK: 0x0648b0, r.ODAK: 0x0648b0}
    esleme.update({r.duvar_rengi(y): 0 for y in range(0, im.height, r.SERIT)})
    for eski, yeni in esleme.items():
        fark = ImageChops.difference(im, Image.new('RGB', im.size, renk(eski)))
        a, b, c = fark.split()
        maske = ImageChops.lighter(a, ImageChops.lighter(b, c)).point(lambda v: 0 if v else 255)
        sonuc.paste(renk(yeni), (0, 0, *im.size), maske)
    # Simge gövdeleri ham paletle çizilir. Yalnız etiketler tema alır.
    for y in (16, 88):
        kutu = (32, y, 60, y+28)
        sonuc.paste(im.crop(kutu), kutu)
    return sonuc


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--sure', type=int, default=0)
    p.add_argument('--gen', type=int, choices=[1024, 1920])
    a = p.parse_args()
    for kip in ((1024, 768), (1920, 1080)):
        if a.gen and kip[0] != a.gen:
            continue
        with TemporaryDirectory(dir='build', prefix='m108-') as td:
            with konuk(Path(td).resolve()/'w', kip=kip, oturum_ac=seri) as (s, adres):
                kesinti(s, adres)
                with patch.object(masa108, 'Masa', Masa139):
                    kayit = kos(s, a.sure, kip)
                assert s.kopma >= 2
                if kayit:
                    sizinti(kayit)
        print('MASA108', kip, 'OK')
