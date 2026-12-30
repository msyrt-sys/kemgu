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


def dongu(s, tur):
    assert len(OLAY) == 7 and tur >= 12
    adlar = list(OLAY)[1:]
    sec = [f'{i}=>{{ {OLAY[ad]} }}' for i, ad in enumerate(adlar)]
    kosul = [f'{i}=>{{ eğer değil ({KONTROL[ad]}) {{ kag_satir("HATA218 {ad}"); ver 87; }} }}'
             for i, ad in enumerate(adlar)]
    ek = olc.oku(DIZIN/'dongu.kem.in')
    for ad, deger in [('AC248', ' '.join(sec)), ('DENETLE248', ' '.join(kosul)),
                      ('SON248', str(2*tur))]:
        ek = olc.degis(ek, ad, deger)
    s = olc.degis(s, 'eğer sira135>0 {', 'eğer sira135>0 ve sira135<=7 {')
    s = olc.degis(s, 'eğer sira135==7 { kag_satir("SON218"); ver 0; }', '')
    yer = 'masa_profil_saat();\n            eşleş sira135'
    s = olc.degis(s, yer, 'eğer sira135>=7 {\n'+ek+'            } değilse { '+yer)
    return olc.degis(s, '            eğer ac135!=0', '            }\n            eğer ac135!=0')


def duz(sat, tur):
    assert [r[0] for r in sat] == list(range(tur+1)), 'kapanış sırası'
    # İlk altı pencere kapandığında yuvalar hazır. İlk tekrardan itibaren eşitlik.
    for no, dolu, tepe in sat:
        assert 0 < dolu <= tepe <= 8*1024*1024
        assert (dolu, tepe) == sat[0][1:], ('kapanışta değişim', sat[0], (no, dolu, tepe))


def zamanlar(an):
    assert [i for i, _ in an] == list(range(2*len(OLAY)+1)), ('işaret sırası', an)
    zaman = [t for _, t in an]
    assert all(x < y for x, y in zip(zaman, zaman[1:])), ('saat sırası', zaman)
    return zaman


def kaynak(s, rgb, tur):
    s = KAYNAK218(s, rgb)
    # İlk üç işlem sunum sayacı. Dördüncüsü 32 baytlık yazı tamponuna
    # serbest listenin başını ve yığının sonunu birlikte örnekler.
    yer = 'değişken p: tam64=masa_kare_profili;'
    s = olc.degis(s, yer, yer+'''
        eğer i==3 { term_sayi_koy(n,0,kem_bos); term_sayi_koy(n,1,kem_bump); ver; }''')
    yer = 'işlev kullanici_main(argc: tam64, argv: tam64) -> tam64 {'
    s = olc.degis(s, yer, yer+' masa_profil_saat();')
    yer = 'değişken olcum_alani: tam64=masa_olcum_alani(&m);'
    s = olc.degis(s, yer, 'masa_profil_saat(); sira135=1; '+yer)
    s = olc.degis(s, 'masa_profil_saat();\n                değişken t218',
                  'eğer sira135>1 { masa_profil_saat(); }\n                değişken t218')
    yer = 'sis_metin("IS218 ");'
    s = olc.degis(s, yer, 'bellek248(sira135,yazi218); '+yer)
    if tur:
        s = dongu(s, tur)
    return s + olc.oku(DIZIN/'bellek.kem.in')


def eklenti(w):
    ek, say = EKLENTI218(w, OLAY)
    subprocess.run(['cc', '-shared', '-O2', '-Wall', '-Werror', '-fPIC',
                    DIZIN/'saat.c', '-o', w/'say.so'], check=True)
    return ek, say


def kos(arm, dosya=olc.KAYNAK, tur=0):
    seri = []
    bekle = olc.bekle
    baslat = 'kabuk_ac' if arm else 'boot'
    ac = getattr(olc.m, baslat)

    def kaydet(*args, **kwargs):
        if tur:
            kwargs['sure'] = 60 if arm else 180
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
            patch.object(olc, 'kaynak', lambda s, rgb: kaynak(s, rgb, tur)), patch.object(olc, 'eklenti', eklenti), \
            patch.object(olc.m, baslat, baslat_olcum), patch.object(olc, 'bekle', kaydet):
        w = Path(td).resolve()
        sonuc, _ = olc.kos(w, arm, olc.oku(dosya))
        an = list(struct.iter_unpack('=QQ', (w/'an').read_bytes()))
        zaman = zamanlar(an)
        ram = re.findall(rb'RAM248 (\d+) (\d+) (\d+)\n', seri[-1])
        if tur:
            sat = [tuple(map(int, r)) for r in ram[len(OLAY):]]
            ram = ram[:len(OLAY)]
            duz(sat, tur)
            print('Aç-kapa', tur, 'ilk, altıncı, son', sat[0], sat[6], sat[-1])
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
    if not __debug__:
        raise RuntimeError('Denetimler kapalı')
    p = argparse.ArgumentParser()
    p.add_argument('--x86', action='store_true')
    p.add_argument('--kaynak', type=Path, default=olc.KAYNAK)
    p.add_argument('--tur', type=int, default=0)
    a = p.parse_args()
    kos(not a.x86, a.kaynak, a.tur)
