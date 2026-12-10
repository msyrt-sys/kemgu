"""Dönüşümde PNG RGBA ve BMP RGB piksellerini bağımsız modellerle denetle."""
import os
from pathlib import Path
import sys

from boru_kahin import BoruConsole
from dalga12_fat import Fat
from dalga12_kahin import boot
from dalga31_png_kahin import kaynak_piksel, png
from dalga31_resim_kahin import oku_bmp, oku_png
from surec_elf import derle
from surec_imaj import imajlar

GEN, YUK = 7, 5


def duzlestir(matris):
    return len(matris[0]), len(matris), [piksel for satir in matris for piksel in satir]


def kos(w):
    elf = w / 'resim.elf'
    derle(os.environ['SUREC_KAHIN_DERLEYICI'], Path('test/kullanici/resim.kem'), elf)
    usb, nvme, sata = imajlar(w, {elf.name: elf.read_bytes()},
                             dosyalar={'alfa.png': png(4, gen=GEN, yuk=YUK)[0]})
    with boot(w, usb[0], nvme, sata, ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)
        c.run('cd /ev/veri')
        komutlar = [
            'resim dondur 90 alfa.png d90.png',
            'resim dondur 180 alfa.png d180.png',
            'resim dondur 270 alfa.png d270.png',
            'resim aynala alfa.png ay.png',
            'resim aynala dikey alfa.png ad.bmp',
            'resim aynala yatay ad.bmp bmd.png',
        ]
        for pid, komut in enumerate(komutlar, 1):
            c.run(komut, f'[resim.elf pid={pid} cikis=0]\n'.encode())
        c.run('resim dondur 45 alfa.png yok.png',
              b'HATA resim acisi 90, 180 veya 270 olmali\n[resim.elf pid=7 cikis=2]\n')
        c.run('resim aynala capraz alfa.png yok.png',
              b'HATA resim aynasi yatay veya dikey olmali\n[resim.elf pid=8 cikis=2]\n')
        c.run('cat yok.png', b'HATA bulunamadi\n')
        c.run('sync')
        c.shutdown()
    fat = Fat(usb[1].read())
    rgba = [[kaynak_piksel(x, y, 4) for x in range(GEN)] for y in range(YUK)]
    beklenen = {
        'd90.png': list(zip(*rgba[::-1])),
        'd180.png': [s[::-1] for s in rgba[::-1]],
        'd270.png': list(zip(*rgba))[::-1],
        'ay.png': [s[::-1] for s in rgba],
    }
    for ad, model in beklenen.items():
        gercek = oku_png(fat.get('/VERI/' + ad))
        assert gercek == duzlestir(model), (ad, gercek, duzlestir(model))
    rgb = [[tuple((v * a + 127) // 255 for v in (r,g,b))
            for r,g,b,a in satir] for satir in rgba[::-1]]
    assert oku_bmp(fat.get('/VERI/ad.bmp')) == duzlestir(rgb)
    assert oku_png(fat.get('/VERI/bmd.png')) == duzlestir(
        [[(*deger, 255) for deger in satir[::-1]] for satir in rgb])
    print('RESIM DONUSUM OK 90/180/270, yatay/dikey, PNG RGBA ve BMP RGB', flush=True)


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
