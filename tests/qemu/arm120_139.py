"""Dalga 120’nin 21 görüntü özetini ARM64 EL0 ve gerçek girişle de doğrula."""
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from bekle import bekle
from dalga43_arm import git, sol
from ekran135 import KAYNAK, bellek_bekle, m
from kabul120 import desen, olaylar
from kosucu.masa120 import beklenen
from psf_kahin import screendump
from uefi_kabuk_kahin import keys


def dene(c):
    hedef = list(beklenen(784))
    sira = 0
    meta = False
    tuslar = {1: 'esc', 15: 'tab', 28: 'ret', 59: 'f1', 60: 'f2', 62: 'f4',
              328: 'up', 333: 'right', 336: 'down'}
    for olay in olaylar():
        if isinstance(olay, str):
            tur, *sayilar = olay.split()
            if tur == 'fare':
                x, y, bas = map(int, sayilar)
                git(c.q, x, y, 1280, 800)
                sol(c.q, bool(bas))
                continue
            kod, harf, bas, mod = map(int, sayilar)
            if kod == 347:
                meta = bool(bas)
            elif harf:
                ad, buyuk = keys(chr(harf))
                c.vurus(ad, 'shift' if buyuk else None)
            else:
                c.vurus(tuslar[kod], 'meta_l' if meta else 'alt' if mod == 4 else None)
            continue
        ad, x, y, n = olay
        assert hedef[sira][0] == ad
        # 1280×800 RAMFB için konumları ve PNG genişliğini uyumla.
        if ad == 'tasi':
            x, y = 224, 152
        if ad == 'dose':
            x = 648
        if ad in ('goruntule', 'png'):
            y = 136 if ad == 'goruntule' else 192
        if ad == 'sec':
            # ARM kurulu imajında BIN öncesinde üç hazır örnek var.
            y = 224
            for _ in range(3):
                c.vurus('down')
        if ad == 'png':
            n = 98
        if ad == 'bellek':
            x = 512

        def oku():
            g, h, veri = screendump(c.q.f, c.w/'alan.ppm', c.q.response)
            if (g, h) != (1280, 800):
                # İlk RAMFB kipi oturum açılınca değişir.
                return g, h
            rgb = b''.join(veri[(i*g+x)*3:(i*g+x+n*8)*3] for i in range(y, y+16))
            return sha256(rgb).hexdigest()

        try:
            bekle(ad, oku, lambda v: v == hedef[sira][1], sure=15, surec=c.p)
        except AssertionError:
            from shutil import copyfile
            copyfile(c.w/'alan.ppm', 'build/arm120_139.ppm')
            raise
        sira += 1
        print('ARM64', sira, ad, 'OK', flush=True)
    assert sira == len(hedef) == 21


def main():
    bellek_bekle()
    with TemporaryDirectory(dir='build', prefix='arm120-') as td:
        w = Path(td).resolve()
        m.derle('build/codegen', KAYNAK, w/'masaustu.elf', arm=True)
        veri = {'BIN': {'RENK.PNG': desen(), 'masaustu.elf': (w/'masaustu.elf').read_bytes()},
                'ayarlar': {'sistem.cfg': b'ekran=1280x800\n'}}
        disk = m.disk_kur(w, veri, yonetici=True)
        img = Path('build/kem_os.img').resolve()
        bellek_bekle()
        with m.kabuk_ac(w/'arm', img, True, disk=disk, ek=(*m.EK, '-no-reboot')) as (s, q, _):
            c = m.Tablet(w, s, q, img)
            m.yonetici_giris(s)
            dene(c)
            c.vurus('esc')
            s.bekle(m.ISTEM)
            s.komut('sonuc', b'0\n')


if __name__ == '__main__':
    main()
