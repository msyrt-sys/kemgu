"""Bağımsız Pillow kaynak piksellerinden pencerenin ölçekli görüntüsünü denetle."""
from pathlib import Path
import sys

from bekle import bekle, tik_bekle
from boru_kahin import BoruConsole
from dalga12_kahin import boot
from dalga33_pencere_kahin import ARKA, IC, ODAK, dugme, git
from dalga34_resim_kahin import gifler, jpegler, model
from dalga35_gezgin_kahin import alan, renk_png
from duzenle_kahin import tamam
from surec_imaj import imajlar


PNG = 'goster --pencere /ev/veri/renk.png'
GIF = 'goster --pencere /ev/veri/gecis.gif'
JPEG = 'goster --pencere /ev/veri/renk420.jpg'


class ResimKonsol(BoruConsole):
    def output(self):
        # Program kapandıktan sonra kabuk PS/2 bırakma paketini günlüğe yazabilir.
        return super().output().replace(b'FARE dx=0 dy=0 dugme=0\n', b'')


def karsilastir(c, ham, x, y, w, h, *, tolerans=0):
    (sw, sh), im = model(ham)
    sx = [3*(i*sw//w) for i in range(w)]
    satirlar = [
        b''.join(im[3*r*sw+i:3*r*sw+i+3] for i in sx)
        for r in range(sh)
    ]
    beklenen = b''.join(satirlar[j*sh//h] for j in range(h))

    def olc():
        sonuc = alan(c, x, y, w, h)
        fark = [abs(a-b) for a, b in zip(sonuc, beklenen, strict=True)]
        return max(fark), sum(fark)/len(fark)

    fark = bekle(f'GOP pencere ({x},{y}) {w}x{h}', olc,
                 lambda f: f[0] <= tolerans and f[1] <= (0.2 if tolerans else 0),
                 sure=12, surec=c.p)
    print(f'RESIM PENCERE {w}x{h} tepe={fark[0]} ortalama={fark[1]:.3f}', flush=True)


def kos(w):
    dosyalar = {'renk.png': renk_png(), 'gecis.gif': gifler()['gecis.gif'],
                'renk420.jpg': jpegler()['renk420.jpg']}
    dosyalar['kisa.png'] = dosyalar['renk.png'][:30]
    usb, nvme, sata = imajlar(w, {'goster.elf': (w/'goster.elf').read_bytes()}, dosyalar=dosyalar)
    with boot(w, usb[0], nvme, sata, fare='ps2', klavye='ps2', ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = ResimKonsol(w, q, p, seri)
        c.input(PNG)
        karsilastir(c, dosyalar['renk.png'], 178, 76, 220, 220)
        assert alan(c, 73, 52, 6, 4) == ODAK * 24
        assert alan(c, 154, 76, 5, 3) == IC * 15
        assert alan(c, 528, 92, 5, 3) == ARKA * 15
        git(c, 506, 306)
        bekle('GOP köşe imleci', lambda: alan(c, 506, 306, 1, 1),
              lambda px: px == b'\xff'*3, sure=7, surec=p)
        dugme(c, True)
        tik_bekle(c.tik, adet=4, surec=p)
        git(c, 306, 186)
        karsilastir(c, dosyalar['renk.png'], 138, 76, 100, 100)
        dugme(c, False)
        assert alan(c, 328, 116, 5, 4) == ARKA * 20
        c.vurus('esc')
        tamam(c, 'goster', 1)

        c.input(GIF)
        karsilastir(c, dosyalar['gecis.gif'], 97, 76, 382, 220)
        c.vurus('q')
        tamam(c, 'goster', 2)

        c.input(JPEG)
        karsilastir(c, dosyalar['renk420.jpg'], 127, 76, 321, 220, tolerans=4)
        c.vurus('q')
        tamam(c, 'goster', 3)

        def bozuk(sonuc):
            assert sonuc.startswith(b'HATA PNG '), sonuc
            assert sonuc.endswith(b'[goster.elf pid=4 cikis=2]\n'), sonuc

        c.run('goster --pencere /ev/veri/kisa.png', bozuk)
        q.call('quit')
        assert p.wait(timeout=5) == 0
    print('RESIM PENCERE OK PNG, GIF, JPEG, yeniden boyut ve bozuk girdi')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
