"""Çizim örneğini QMP screendump ve Python piksel modeliyle doğrular."""
import os
from pathlib import Path
import sys

from boru_kahin import BoruConsole
from dalga12_kahin import boot, wait_for
from psf_kahin import font_yukle, glif_ciz, screendump
from surec_elf import derle
from surec_imaj import imajlar


def model(w, h):
    img = [0] * (w * h)
    for y in range(13, 39):
        for x in range(9, 50):
            img[y * w + x] = 0xf56132
    for x in range(86):
        img[19 * w + x] = 0x70ff81
    for y in range(33):
        img[(16 + y) * w + 110 - y] = 0x107fff

    # Her sütun için dairenin sürekli sınırı, en yakın piksele yuvarlanır.
    r = 17
    for j in range(-r, r + 1):
        k = round((r * r - j * j) ** .5)
        if abs(j) <= k:
            for s in (-1, 1):
                img[(57 + j) * w + 72 + s * k] = 0x00cacc
                img[(57 + s * k) * w + 72 + j] = 0x00cacc
    f = font_yukle()
    for i, k in enumerate('KEMGU'):
        glif_ciz(img, w, h, f, 6 + i * 8, 84, ord(k), 0xfafaec, 0)
    return b''.join(k.to_bytes(3, 'big') for k in img)


def kos(w):
    elf = w / 'ciz.elf'
    derle(os.environ['SUREC_KAHIN_DERLEYICI'], Path('test/kullanici/ciz.kem'), elf)
    usb, nvme, sata = imajlar(w, {elf.name: elf.read_bytes()})
    with boot(w, usb[0], nvme, sata, ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)
        c.input('baslat ciz')
        beklenen = None

        def karsilastir():
            nonlocal beklenen
            gen, yuk, px = screendump(q.f, w / 'ciz.ppm', q.response)
            if beklenen is None:
                beklenen = model(gen, yuk)
            return px == beklenen

        try:
            wait_for(p, karsilastir, seconds=12)
        except AssertionError as e:
            raise AssertionError("Çizim ekranı piksel modelinden farklı") from e
        c.vurus('q')
        wait_for(p, lambda: b'[ciz.elf pid=1 cikis=0]\n' in seri.read_bytes())
        print('QMP ekranı: çizgi, kırpma, dikdörtgen, daire, PSF metin piksel eşit', flush=True)


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
