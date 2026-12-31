"""QMP'nin gerçek karesinden sabit pencereyi al. Saat ve yük çubuğu dışarıda."""
from pathlib import Path

from PIL import Image
from psf_kahin import screendump
import gorunum139 as r

DIZIN = Path('belgeler/oturum/ekran')


def kaydet(c, ad, tarayici=False):
    c.hazir()
    g, h, veri = screendump(c.q.f, c.w/'kare.ppm', c.q.response)
    assert (g, h) == (1280, 800)
    if tarayici:
        # Üçüncü pencere araç çubuksuz, 560 × 344.
        x, y, en, boy = 96, 80, 560, 344
    else:
        _, x, y, en, boy = r.pencere(g, h, 2)
    pencere = Image.frombytes('RGB', (g, h), veri).crop((x, y, x+en, y+boy))
    pencere.save(c.w/(ad+'.png'))


def denetle(w, yaz):
    for ad in ('dizin', 'bag', 'arama', 'ag'):
        yol = DIZIN/(ad+'.png')
        veri = (w/yol.name).read_bytes()
        if yaz:
            DIZIN.mkdir(exist_ok=True)
            yol.write_bytes(veri)
        else:
            with Image.open(w/yol.name) as gelen, Image.open(yol) as beklenen:
                if (beklenen.mode != 'RGB' or gelen.size != beklenen.size
                        or gelen.tobytes() != beklenen.tobytes()):
                    raise ValueError(f'Kılavuz karesi farklı {ad}')
        print('RGB285', ad, len(veri))
