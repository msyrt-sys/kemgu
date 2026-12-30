"""Aynı olay zincirinde masaüstü ELF komutları ve sunulan piksel sayıları."""
import argparse
from hashlib import sha256
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

sys.path.insert(0, 'tests/masa218')
import olc

OLAY = {
    'acilis': (),
    'tut': olc.fare(138, 76),
    'tasi': olc.fare(244, 168),
    'birak': olc.fare(244, 168, 0),
    'imlec': olc.fare(375, 224, 0),
    'menu': olc.tus(59, mod=4),
    'kapat': olc.tus(1),
    'belge': olc.OLAY['belge'],
    'sayfa': olc.tus(337),
    'kaydir': olc.tus(336),
    'metinde': olc.fare(421, 319, 0),
    'kenar': olc.fare(1279, 775, 0),
}
KONTROL = {
    'acilis': 'm.gen==1280 ve m.odak==1',
    'imlec': 'm.fare_x==375 ve m.fare_y==224',
    'menu': 'menu.acik',
    'kapat': 'değil menu.acik',
    'belge': olc.KONTROL['belge'],
    'kaydir': olc.KONTROL['kaydir'],
    'metinde': 'm.fare_x==421 ve m.fare_y==319',
    'kenar': 'm.fare_x==1279 ve m.fare_y==775',
}
kaynak218 = olc.kaynak


def kaynak(s, rgb):
    # İlk zaman penceresi, hasar tamponunun kuruluşundan ilk olay beklemeye kadar.
    s = kaynak218(s, rgb)
    yer = 'değişken h: MasaHasar=masa_hasar_kur(&m,is+512,ayir_gen);'
    s = olc.degis(s, yer, '''
    sira135=1;
    term_sayi_koy(say218,0,0); term_sayi_koy(say218,1,0); term_sayi_koy(say218,2,0);
    masa_profil_saat();
    '''+yer)
    if rgb:
        if 'değişken sakla: mantıksal=tr.olcek' in s:
            s = olc.degis(s, 'sakla: mantıksal=tr.olcek', 'sakla: mantıksal=değil tam218_mi() ve tr.olcek')
        yer = 'h.iz=iz218;'
        s = olc.degis(s, yer, '''
                eğer menu.acik {
                    h.menu_sol= -1;
                    eğer değil masa_menu_ciz(&değişken h,&m,&menu,yanlış) { ver 77; }
                }
                '''+yer)
    return s


def boyut(n):
    return 0 < n <= 1572864


def kos(arm, rgb=False, dosya=olc.KAYNAK):
    with patch.dict(os.environ, KEMGU_HIZLANDIRICI='tcg'), \
            TemporaryDirectory(dir='build', prefix='m231-') as td, \
            patch.dict(olc.OLAY, OLAY, clear=True), patch.dict(olc.KONTROL, KONTROL, clear=True), \
            patch.object(olc, 'kaynak', kaynak):
        w = Path(td).resolve()
        sonuc, _ = olc.kos(w, arm, olc.oku(dosya), rgb)
        n = (w/'masaustu.elf').stat().st_size
        print('Ölçüm ELF', n)
        assert boyut(n), n
        return {ad: (n, ekran//4, alan//4) for ad, (n, ekran, _, alan, _) in sonuc.items()}


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--x86', action='store_true')
    p.add_argument('--rgb', action='store_true')
    p.add_argument('--kaynak', type=Path, default=olc.KAYNAK)
    a = p.parse_args()
    eslik = olc.eslik

    def ozet(ad, ham, tam):
        eslik(ad, ham, tam)
        print('RGB231', ad, sha256(ham).hexdigest())

    with patch.object(olc, 'eslik', ozet):
        print(kos(not a.x86, a.rgb, a.kaynak))
