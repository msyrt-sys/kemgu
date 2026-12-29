"""Masaüstü terminalini renk, seçim, pano ve kaydırma için gerçek GOP ile ölç."""

from surec_elf import CODEGEN
import os
from pathlib import Path
import shutil
import sys

from dalga33_pencere_kahin import (bekle, boot, derle, dugme, ekran, fare_olayi,
                                  git, imajlar, screendump, uygulamayi_kapat, yazi)
from surec_kahin import SurecConsole


def satiri_bul(c, metin, renk=bytes.fromhex('e6eef5'), sonra=0, *, pencere=(192, 128), satirlar=8, baslangic=None):
    noktalar = []
    yazi(lambda x, y, n, rgb: noktalar.append((x, y)), 0, 0, metin)

    def olc():
        gen, _, b = screendump(c.q.f, c.w / 'dalga36-terminal.ppm', c.q.response)
        for s in range(satirlar):
            x, ilk = baslangic or (pencere[0]+8, pencere[1]+28)
            y = ilk+s*16
            if y > sonra and all(b[3*(gen*(y+gy)+x+gx):3*(gen*(y+gy)+x+gx)+3] == renk for gx, gy in noktalar):
                return x, y
        return None

    return bekle(f'GOP terminal {metin!r}', olc, sure=15, surec=c.p)


def kos(w):
    derleyici = CODEGEN
    masa = w / 'masaustu.elf'
    tarih = w / 'tarih.elf'
    kaynak = w / 'tarih.kem'
    shutil.copyfile('tests/drivers/ekran/dalga36_terminal_konuk.kem.in', kaynak)
    derle(derleyici, os.environ.get('DALGA36_TERMINAL_KAYNAK', 'test/kullanici/masaustu.kem'), masa)
    derle(derleyici, kaynak, tarih)
    usb, nvme, sata = imajlar(w, {'masaustu.elf': masa.read_bytes(), 'tarih.elf': tarih.read_bytes()})
    with boot(w, usb[0], nvme, sata, klavye='ps2', ag_aygitlari=('-nic', 'none')) as (q, proc, seri):
        c = SurecConsole(w, q, proc, seri)
        konum = len(c.output())
        c.input('baslat masaustu terminal')
        ekran(c, ((1, 64, 64), (2, 192, 128)), 2, (0, 0), 'terminal açıldı', {1: ['> '], 2: ['> ']})
        c.input('cd /diskler/usb0p2/bin')
        c.input('ls /diskler')
        satiri_bul(c, 'usb0p2/', bytes.fromhex('55ffff'))
        c.input('echo pano')
        x, y = satiri_bul(c, 'pano')
        git(c, x+4, y+6)
        dugme(c, True)
        # Hareketin ilk paketi düğmenin aynı hücredeki basışını da taşır.
        git(c, x+5, y+6)
        git(c, x+28, y+6)
        dugme(c, False)
        git(c, x+112, y+6)
        c.vurus('c', 'ctrl', 'shift')
        c.vurus('v', 'ctrl', 'shift')
        satiri_bul(c, '> pano')
        c.vurus('ret')
        _, yanit_y = satiri_bul(c, 'Komutlar: pwd cd echo ls')
        fare_olayi(c, 'btn', button='middle', down=True)
        git(c, x+113, y+6)
        fare_olayi(c, 'btn', button='middle', down=False)
        satiri_bul(c, '> pano', sonra=yanit_y)
        for _ in range(4):
            c.vurus('backspace')
        c.input('calistir tarih.elf')
        satiri_bul(c, 'gecmis 1002')
        satiri_bul(c, '> ', sonra=250)
        c.vurus('pgup')
        satiri_bul(c, 'gecmis 994')
        c.vurus('pgdn')
        satiri_bul(c, 'gecmis 1002')
        uygulamayi_kapat(c, konum, 'baslat masaustu terminal')
        c.shutdown()
    print('TERMINAL VT OK: renkli ls, fare seçimi, iki yapıştırma yolu, çocuk çıktısı ve geçmiş', flush=True)


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
