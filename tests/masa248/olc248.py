"""Çekirdek girişinden ilk kareye, ardından altı uygulamanın ilk sunumuna."""
import argparse
import os
from pathlib import Path
import re
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

sys.path.insert(0, 'tests/masa218')
import olc

DIZIN = Path(__file__).resolve().parent
OLAY = {
    'masa': (),
    'terminal': olc.OLAY['uygulama'],
    'dosyalar': 'ac135=MENU_DOSYALAR;',
    'belge': olc.OLAY['belge'],
    'resim': olc.OLAY['resim'],
    'ayar': olc.OLAY['ayar'],
    'izle': olc.OLAY['izle'],
}
KONTROL = {
    'masa': 'm.gen==1280 ve m.odak==1',
    'terminal': olc.KONTROL['uygulama'],
    'dosyalar': 't218.tur==MENU_DOSYALAR ve dizi_boyut(t218.dosya.girdiler)>=4',
    **{k: olc.KONTROL[k] for k in ('belge', 'resim', 'ayar', 'izle')},
}
KAYNAK218 = olc.kaynak
EKLENTI218 = olc.eklenti


def kaynak(s, rgb):
    s = KAYNAK218(s, rgb)
    yer = 'işlev kullanici_main(argc: tam64, argv: tam64) -> tam64 {'
    s = olc.degis(s, yer, yer+' masa_profil_saat();')
    yer = 'değişken olcum_alani: tam64=masa_olcum_alani(&m);'
    s = olc.degis(s, yer, 'masa_profil_saat(); sira135=1; '+yer)
    s = olc.degis(s, 'masa_profil_saat();\n                değişken t218',
                  'eğer sira135>1 { masa_profil_saat(); }\n                değişken t218')
    yer = 'sis_metin("IS218 ");'
    s = olc.degis(s, yer, 'bellek248(sira135,yazi218); '+yer)
    return s + olc.oku(DIZIN/'bellek.kem.in')


def eklenti(w):
    ek, say = EKLENTI218(w, OLAY)
    subprocess.run(['cc', '-shared', '-O2', '-Wall', '-Werror', '-fPIC',
                    DIZIN/'saat.c', '-o', w/'say.so'], check=True)
    return ek, say


def kos(arm, dosya=olc.KAYNAK):
    seri = []
    bekle = olc.bekle
    baslat = 'kabuk_ac' if arm else 'boot'
    ac = getattr(olc.m, baslat)

    def kaydet(*args, **kwargs):
        b = bekle(*args, **kwargs)
        seri.append(b)
        return b

    def baslat_olcum(*args, **kwargs):
        elf = Path('build/kem_os.elf') if arm else w/'k.elf'
        with elf.open('rb') as f:
            bas = f.read(32)
        assert bas[:6] == b'\x7fELF\x02\x01'
        giris, = struct.unpack_from('<Q', bas, 24)
        ad = 'ek' if arm else 'qemu_ek'
        ek = list(kwargs[ad])
        ek[ek.index('-plugin')+1] += f',giris={giris},an={w}/an'
        return ac(*args, **{**kwargs, ad: ek})

    kontrol = {ad: f'm.odak=={i} ve dizi_boyut(oturumlar)=={i} ve ({KONTROL[ad]})'
               for i, ad in enumerate(OLAY, 1)}
    with TemporaryDirectory(dir='build', prefix='m248-') as td, \
            patch.dict(os.environ, KEMGU_HIZLANDIRICI='tcg'), \
            patch.dict(olc.OLAY, OLAY, clear=True), patch.dict(olc.KONTROL, kontrol, clear=True), \
            patch.object(olc, 'kaynak', kaynak), patch.object(olc, 'eklenti', eklenti), \
            patch.object(olc.m, baslat, baslat_olcum), patch.object(olc, 'bekle', kaydet):
        w = Path(td).resolve()
        sonuc, _ = olc.kos(w, arm, olc.oku(dosya))
        an = list(struct.iter_unpack('=QQ', (w/'an').read_bytes()))
        assert [i for i, _ in an] == list(range(2*len(OLAY)+1)), an
        zaman = [t for _, t in an]
        assert all(x < y for x, y in zip(zaman, zaman[1:]))
        ram = re.findall(rb'RAM248 (\d+) (\d+) (\d+)\n', seri[-1])
        print('Çekirdek → ilk kare ms', (zaman[2]-zaman[0])/1e6)
        satir = {}
        for i, (ad, veri) in enumerate(zip(OLAY, ram, strict=True), 1):
            no, dolu, tepe = map(int, veri)
            assert no == i and 0 < dolu <= tepe <= 8*1024*1024
            n, ekran = sonuc[ad][:2]
            assert ekran > 0
            satir[ad] = n, dolu, tepe
            print('ARM' if arm else 'PC', ad, (zaman[2*i]-zaman[2*i-1])/1e6, n, dolu, tepe)
        return satir


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--x86', action='store_true')
    p.add_argument('--kaynak', type=Path, default=olc.KAYNAK)
    a = p.parse_args()
    kos(not a.x86, a.kaynak)
