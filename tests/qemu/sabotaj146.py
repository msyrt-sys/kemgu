"""Dalga 146. Tek kusur ekle, gerçek kâhinin aynı kareyi reddetmesini iste."""
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from PIL import Image

import dalga42_masaustu_kahin as d42
import ekran85
import gorunum139 as r
from masa108 import Masa139, liste_hedef
from masa_model139 import model, sahne, yaz
from masa_ozet import ozetler
from masa_piksel import karsilastir
from masa_temel import alan, yazi_denetle
from masa_tur import model_tur
from tur107 import baslik


def boz(veri, gen, x, y):
    i = 3*(gen*y+x)
    return veri[:i]+bytes([veri[i] ^ 1])+veri[i+1:]


def ret(ad, dene):
    try:
        dene()
    except (AssertionError, ValueError):
        print('Sabotaj yakalandı', ad)
        return
    raise AssertionError(ad+' bozuk kareyi kabul etti')


def hucreler():
    # Önceki dalgadan saklanan gerçek QEMU görüntüsü. Bekleme döngüsünün
    # kararını tek karede dene, zaman aşımını olumsuz sonuç olarak sayma.
    with Image.open('docs/drivers/codex139_ekran/sonra_1280x800_terminal.png') as im:
        veri = im.convert('RGB').tobytes()
    x, y = r.baslik()
    c = SimpleNamespace(w=Path('build'), q=SimpleNamespace(f=None, response=None), p=None)

    def dene(kare, sol, ust):
        with patch.object(d42, 'screendump', return_value=(1280, 800, kare)), \
                patch.object(d42, 'bekle', lambda ad, oku, **kw: oku()):
            satir, _ = d42.uygulama_hucre(c, sol, ust, 'Terminal 1', arka=r.ODAK)
            assert satir == ust

    dene(veri, x, y)
    for ad, dx, dy in [('kurulum', 8, 0), ('kilavuz', -8, 0), ('kilavuz137', 0, 16),
                       ('x86_ortak_disk', 0, -16), ('x86_ek89', 1, 0), ('arm_bosta106', 0, 1),
                       ('x86_kabul89', -1, 0), ('x86_akicilik89', 0, -1)]:
        ret(ad, lambda: dene(veri, x+dx, y+dy))
    ret('başlık rengi', lambda: dene(boz(veri, 1280, x, y), x, y))

    import piksel139

    def istem(kare):
        with patch.object(piksel139, 'screendump', return_value=(1280, 800, kare)), \
                patch.object(piksel139, 'bekle', lambda ad, oku, **kw: oku()):
            assert piksel139.istem(c, 'a'*20)

    satir = model(1280, 800, girdi='a'*20)
    istem(satir)
    ret('arm_bosta106 ayraç', lambda: istem(boz(satir, 1280, 120, 128)))


def ozetler_ve_govde():
    for ad, gen, yuk in [('pxe107', 1280, 800), ('x86_masaustu_pxe', 1024, 768)]:
        hedef = model(gen, yuk)
        p = r.pencere(gen, yuk)
        satirlar = b'\n'.join(ozetler(hedef, gen, yuk, p))
        karsilastir(satirlar, hedef, hedef, gen, yuk)
        ret(ad, lambda: karsilastir(satirlar, boz(hedef, gen, gen-96, 16), hedef, gen, yuk))
    for adim, _, p, veri in model_tur():
        satirlar = b'\n'.join(ozetler(veri, 1024, 768, p))
        ret('g6_kabul_prova '+adim, lambda: karsilastir(
            satirlar, boz(veri, 1024, p[1], p[2]), veri, 1024, 768, p))
    x, y = r.baslik()
    veri = model(1024, 768)
    yazi_denetle(veri, x, y, 'Terminal 1', r.ODAK.to_bytes(3, 'big'))
    ret('x86_masaustu_temel', lambda: yazi_denetle(
        boz(veri, 1024, x, y), x, y, 'Terminal 1', r.ODAK.to_bytes(3, 'big')))
    # GOP kâhini BGR, PSF modeli RGB kullanır.
    renk = baslik('Terminal 1', r.ODAK, r.ON)
    glif = alan(veri, x, y, 80, 16)
    assert glif == b''.join(renk[i:i+3][::-1] for i in range(0, len(renk), 3))


def ilk_kareler():
    import gecikme107 as gecikme
    import masa_dayanim as dayanim

    class SonrakiAdim(Exception):
        pass

    def dur(*args):
        raise SonrakiAdim

    c = SimpleNamespace(w=Path('build'), q=SimpleNamespace(f=None, response=None))
    ilk = model(1280, 800, fare=(1125, 640))
    acik = model(1024, 768, (dayanim.ILK, dayanim.IKI), 2)

    def gecikme_kontrol(veri):
        with patch.multiple(gecikme, git=lambda *a: None, oku=lambda _: None, tikla=dur,
                            screendump=lambda *a: (1280, 800, veri)):
            gecikme.piksel(c)

    def dayanim_kontrol(veri):
        def bos(*args):
            pass
        with patch.multiple(dayanim, dinle=bos, yanit=bos, simgeler=bos, tus=bos, fare=dur):
            dayanim.dongu(None, lambda: veri, None, None)

    # Gerçek kâhin sağlam ilk kareyi geçip ikinci eylemi istemelidir.
    for ad, dene, veri, gen, no in [('gecikme107', gecikme_kontrol, ilk, 1280, 1),
                                    ('x86_masaustu_dayanim_kisa', dayanim_kontrol, acik, 1024, 2)]:
        try:
            dene(veri)
        except SonrakiAdim:
            pass
        else:
            raise AssertionError(ad)
        ret(ad, lambda: dene(boz(veri, gen, *r.baslik(no))))


def seri():
    for adim in ekran85.adimlar():
        ad, _, x, y, _ = adim
        veri = ekran85.hedef(adim)
        p = (1, x, y)
        ekran85.denetle(adim, ozetler(veri, *ekran85.GOP, p))
        ret('gop_tam_hd '+ad, lambda: ekran85.denetle(
            adim, ozetler(boz(veri, 1920, x, y), *ekran85.GOP, p)))
    for boy in ((1024, 768), (1920, 1080)):
        veri = model(*boy)
        s = SimpleNamespace(goruntu=lambda g, h: veri)
        masa = Masa139(s, *boy)
        p = r.pencere(*masa.boy)
        kayit = b'\n'.join(ozetler(veri, *boy, p))
        masa.denetle('İlk pencere', veri=kayit)
        s.goruntu = lambda g, h: boz(veri, g, p[1]*masa.z, p[2]*masa.z)
        ret(f'masa108 {boy}', lambda: masa.denetle('İlk pencere', veri=kayit))


def sayac():
    boy = (1024, 768)
    p = r.pencere(*boy, 2)
    for oran in ('--', '0', '37', '100', '101'):
        im = sahne(boy, p, 'Görev yöneticisi')
        bos = im.tobytes()
        yaz(im, 120, 160, 'CPU '+oran+'%')
        yaz(im, 216, 160, 'C0 37%')
        veri = im.tobytes()
        sonuc = liste_hedef(bos, veri, boy, p)
        if oran == '101':
            assert sonuc is None
        else:
            assert sonuc == veri
            assert liste_hedef(bos, boz(veri, 1024, 216, 160), boy, p) is None
    print('Sabotaj yakalandı masa108 CPU glifi ve yüzde aralığı')


def eski_pencereler():
    import belge15_kahin as belge
    import dalga43_arm as arm
    from goruntu97 import sabit_alan, KOK

    def bekle(ad, oku, uygun=bool, **kw):
        assert uygun(oku()), ad

    c = SimpleNamespace(w=Path('build'), q=SimpleNamespace(f=None, response=None), p=None,
                        surec=None, input=lambda _: None, output=lambda: b'', expected=b'')
    with Image.open(KOK/'terminal.png') as im:
        veri = im.convert('RGB')
    kotu = Image.frombytes('RGB', veri.size, boz(veri.tobytes(), veri.width, 8, 4))

    def kilavuz(im):
        assert sabit_alan(im, 'terminal') == sabit_alan(veri, 'terminal')

    def girdi(im):
        with patch.object(arm, 'screendump', return_value=(*im.size, im.tobytes())), \
                patch.object(arm, 'bekle', bekle):
            _, hucre = arm.piksel_kahini(c.w, c, c.q)
            hucre(8, 4, 'Terminal', arka=r.PNC_ODAK)

    for ad, dene in [('kurulum_qemu', kilavuz), ('arm_girdi89', girdi)]:
        dene(veri)
        ret(ad, lambda: dene(kotu))

    def cerceve(bozuk):
        from dalga33_pencere_kahin import kare
        veri = bytearray(kare([(1, 32, 24, 256, 144)], 1, (0, 0), gen=320, yuk=200))
        i = 3*(96*320+48)
        veri[i:i+672] = b'\xff'*672
        if bozuk:
            veri[i] ^= 1
        with patch.object(belge, 'screendump', return_value=(320, 200, veri)), \
                patch.object(belge, 'wait_for', bekle), patch.object(belge, 'tus'), \
                patch.object(belge, 'tamam'):
            belge.pencere(c)

    cerceve(False)
    ret('bm_x86_belge15', lambda: cerceve(True))
    hedef = model(1280, 800)

    def masa(veri):
        with patch.object(d42, 'screendump', return_value=(1280, 800, veri)), \
                patch.object(d42, 'bekle', bekle):
            d42.ekran_bekle(c, hedef[:1280*776*3], 'ilk', 1280, 776)

    masa(hedef)
    ret('bm_x86_ekran_fare_bolum_ps2', lambda: masa(boz(hedef, 1280, *r.baslik())))


if __name__ == '__main__':
    sayac()
    ilk_kareler()
    eski_pencereler()
    hucreler()
    ozetler_ve_govde()
    seri()
