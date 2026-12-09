"""QMP USB fare ile çizim yüzeyinde imleç hareketini piksel piksel doğrular."""
import os
from pathlib import Path
import sys

from boru_kahin import BoruConsole
from dalga12_kahin import boot, wait_for
from dalga29_ciz_kahin import model
from psf_kahin import screendump
from surec_elf import derle
from surec_imaj import imajlar


def gorsel(boy, konum):
    w, h = boy
    sonuc = bytearray(model(w, h))
    if konum is not None:
        x, y = konum
        kollar = [(x + i, y) for i in range(-4, 5)] + [(x, y + i) for i in range(-4, 5)]
        for px, py in kollar:
            if 0 <= px < 128 and 0 <= py < 112:
                bas = (py * w + px) * 3
                sonuc[bas:bas+3] = b'\xff\xff\0'
    return bytes(sonuc)


def kos(w):
    elf = w / 'ciz.elf'
    derle(os.environ['SUREC_KAHIN_DERLEYICI'], Path('test/kullanici/ciz.kem'), elf)
    usb, nvme, sata = imajlar(w, {elf.name: elf.read_bytes()})
    with boot(w, usb[0], nvme, sata, fare='usb', ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)
        c.input('baslat ciz')
        gen, yuk, _ = screendump(q.f, w / 'fare.ppm', q.response)

        def bekle(konum):
            bek = gorsel((gen, yuk), konum)
            try:
                wait_for(p, lambda: screendump(q.f, w / 'fare.ppm', q.response)[2] == bek, seconds=10)
            except AssertionError as e:
                raise AssertionError(f'USB fare piksel eşitliği: {konum}') from e

        def hareket(x, y):
            q.call('input-send-event', {'events': [
                {'type': 'rel', 'data': {'axis': 'x', 'value': x}},
                {'type': 'rel', 'data': {'axis': 'y', 'value': y}},
            ]})

        bekle(None)
        hareket(41, 37)
        bekle((41, 37))
        hareket(19, 17)
        bekle((60, 54))
        c.vurus('q')
        wait_for(p, lambda: b'[ciz.elf pid=1 cikis=0]\n' in seri.read_bytes())
    print('USB fare: iki konum, eski piksellerin geri yüklenmesi ve Q ile çıkış doğrulandı')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
