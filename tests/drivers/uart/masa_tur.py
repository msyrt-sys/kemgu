"""H6 pencere turu. Her adımın sonunda görünür pencereler çizim sırasındadır."""
from bekle import bekle
from dalga75 import Bellek
from dalga33_pencere_kahin import git, dugme
from masa_piksel import ILK, IKI, TASINDI, model, karsilastir, ozetler
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import masaustu_oyna
from tus import Vurucu

TUS = {'alt': 56, 'f1': 59, 'ret': 28, 'tab': 15, 'meta_l': 347, 'right': 333, 'up': 328, 'f4': 62}
YARIM = (2, 512, 0, 512, 744)
CEYREK = (2, 512, 0, 512, 372)
TUR = (
    ('aç', ('alt f1', 'ret'), (ILK, IKI)),
    ('odak', ('alt tab',), (IKI, ILK)),
    ('geri', ('alt tab',), (ILK, IKI)),
    ('taşı', ((152, 106, 0), (152, 106, 1), (256, 154, 1), (256, 154, 0)), (ILK, TASINDI)),
    ('yarım', ('meta_l right',), (ILK, YARIM)),
    ('çeyrek', ('meta_l up',), (ILK, CEYREK)),
    ('küçült', ((983, 10, 0), (983, 10, 1), (983, 10, 0)), (ILK,)),
    ('geri aç', ((304, 756, 0), (304, 756, 1), (304, 756, 0), (0, 0, 0)), (ILK, CEYREK)),
    ('kapat', ('alt f4',), (ILK,)),
)


class Usb(Bellek):
    p = None
    sol = False
    vurucu = None

    def alan_bekle(self, pencere):
        # GOP yazımı ve uygulamanın alan bildirimi ayrı sistem çağrıları.
        # İlk özet isteğini ikincisinden sonra yap. Pikseli ayrıca karşılaştır.
        _, x, y, *boyut = pencere
        g, h = boyut or (272, 160)
        alan = x | y << 16 | g << 32 | h << 48
        bekle('Etkin pencere alanı', lambda: self.sayi('ksv_masa_alan'), lambda a: a == alan)

    def gonder(self, olay):
        if isinstance(olay, str):
            if self.vurucu is None:
                self.vurucu = Vurucu(self.q.call, lambda: self.sayi('kl_rapor_sayisi'))
            *degistiriciler, ad = olay.split()
            self.vurucu.vur(ad, *degistiriciler)
            return
        x, y, bas = olay
        git(self, x, y)
        if self.sol != bool(bas):
            adr = int.from_bytes(self.oku(self.sayi('bh_kayitlar')+96, 8), 'little')
            dugme(self, bool(bas))
            bekle('USB sol', lambda: self.oku(adr, 1)[0], lambda b: b & 1 == bas)
            self.sol = bool(bas)



def komutlar(olay):
    if not isinstance(olay, str):
        yield 'fare %d %d %d' % olay
        return
    adlar = olay.split()
    if len(adlar) == 2:
        yield f'tus {TUS[adlar[0]]} 0 1 0'
    mod = 4 if adlar[0] == 'alt' else 0
    yield f'tus {TUS[adlar[-1]]} 0 2 {mod}'
    if len(adlar) == 2:
        yield f'tus {TUS[adlar[0]]} 0 0 0'


def model_tur():
    imlec = (0, 0)
    for ad, olaylar, pencereler in (('ilk', (), (ILK,)), *TUR):
        for olay in olaylar:
            if not isinstance(olay, str):
                imlec = olay[:2]
        p = pencereler[-1]
        yield ad, olaylar, p, model(1024, 768, pencereler, p[0], imlec)


def tablo():
    for ad, olaylar, p, veri in model_tur():
        komut = ','.join(k for o in olaylar for k in komutlar(o))
        alanlar = [o.decode() for o in ozetler(veri, 1024, 768, p)]
        yield '\t'.join((ad, komut, *alanlar))+'\n'


@contextmanager
def qemu_tablo():
    # Fiziksel koşucunun arşiv tablosuna yazmadan aynı ayrıştırıcıyı kullan.
    with TemporaryDirectory(dir='build') as td:
        yol = Path(td)/'tur.tsv'
        yol.write_text(''.join(tablo()), encoding='utf-8', newline='')
        with patch.object(masaustu_oyna, 'TABLO', yol):
            yield


def tur(s, oku, usb=None):
    sonuc = []
    adimlar = model_tur()

    def gozle(ad, satirlar):
        beklenen_ad, _, p, beklenen = next(adimlar)
        assert ad == beklenen_ad
        veri = oku()
        assert veri.startswith(beklenen[:744*3072]), ad
        karsilastir(satirlar, veri, beklenen, 1024, 768, p)
        sonuc.append(ozetler(veri, 1024, 768, p))

    if usb:
        for ad, olaylar, p, beklenen in model_tur():
            for olay in olaylar:
                usb.gonder(olay)
            usb.alan_bekle(p)
            govde = beklenen[:744*3072]
            bekle(ad, oku, lambda v: v.startswith(govde), sure=15, aralik=.1)
            gozle(ad, s.komut('ekran ozet'))
    else:
        with qemu_tablo():
            masaustu_oyna.oyna(s, gozle)
    assert len(sonuc) == len(TUR)+1
    return sonuc


if __name__ == '__main__':
    print(''.join(tablo()), end='')
