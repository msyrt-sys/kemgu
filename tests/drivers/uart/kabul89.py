"""H6, aynı FAT girdisi ve metin düzenleme dizisiyle GOP ve RAMFB kabulü."""
from functools import partial
from pathlib import Path
import ramfb_eski
from dalga42_masaustu_kahin import cift_tikla
import gorunum139 as r
from tempfile import TemporaryDirectory
import sys

from arm_ramfb_kahin import kabuk_ac
from arm_kabuk_parite import ISTEM
from dalga43_arm import EK, tus, piksel_kahini
from dalga43_masaustu import (ACILIS, CEKIRDEK, acilis_konsolu, baslat, boot, cekirdek_derle,
                              derle, git, imaj, kapat, kurulu_imaj, tus_vur,
                              uygulama_hucre, veri_yukle)
from dalga12_fat import Fat
from masa_ozet import arm_hazir
from masa_temel import resim_denetle, duvar_ornekleri
from uefi_kabuk_kahin import keys
from psf_kahin import screendump
from bekle import bekle

KIPLER = [(1024, 768), (1920, 1080), (2560, 1440)]
TR = 'ğüşıöçİ'
AD = TR+'.txt'
ODAK, SEC, DURUM = r.PNC_ODAK, r.PANEL, r.ALT


def fikstur(gen, yuk):
    return {'ayarlar': {'sistem.cfg': f'ekran={gen}x{yuk}\nklavye=tr-q\n'.encode()},
            '': {AD: b'not', 'resim.png': duvar_ornekleri()[0][1],
                 'bozuk.png': duvar_ornekleri()[2][1]}}


def yaz(bas, metin, beklet=None):
    for i, harf in enumerate(metin, 1):
        kod, buyuk = {'ü': ('bracket_right', False), 'ö': ('comma', False)}.get(harf, keys(harf))
        bas(kod, *(['shift'] if buyuk else []))
        if beklet:
            beklet(metin[:i])


def duzenle(bas, hucre, arm, boy):
    if arm:
        x, y, alt, renk = 120, 100, 116, SEC
        hucre(x, y-24, 'Düzenle', arka=ODAK)
    else:
        _, sol, ust, _, boyut = r.pencere(*boy, 3)
        x, y, alt, renk = sol+64, ust+64, ust+min(boyut-24, 64+47*16), DURUM
        hucre(*r.baslik(3, *boy), 'Düzenle', arka=r.ODAK)

    def durum(metin):
        hucre(x if arm else sol+8, alt, metin, arka=renk)
    hucre(x+8, y, 'ot')
    yaz(bas, TR, lambda s: hucre(x, y, s))
    bas('left')
    bas('backspace')
    hucre(x, y, TR[:-2])
    bas('right')
    hucre(x, y, TR[:-2]+'İ')
    bas('left')
    yaz(bas, 'ç')
    bas('right')
    hucre(x, y, TR)
    for s, sonuc in [('zzz', 'Bulunamadı'), (TR, 'Bulundu')]:
        bas('f', 'ctrl')
        yaz(bas, s, (lambda v: hucre(x, alt, 'Ara '+v, arka=renk)) if arm else None)
        bas('ret')
        durum(sonuc)
    if not arm:
        hucre(x, y, TR, arka=r.ODAK)
    bas('s', 'ctrl')
    durum('Kaydedildi')
    bas('f4', 'alt')


def senaryo(bas, hucre, kare, boy, arm, ac):
    vurgu = ODAK if arm else r.ODAK
    _, _, _, en, h = r.pencere(*boy, 2)

    def hata(no, metin):
        hucre(*r.kutu(*boy, no), metin, arka=r.HATA, on=r.HATA_ON)
        bas('ret')

    def baslik(ad):
        hucre(x, y, ad, arka=vurgu)

    def ara(s, ad):
        bas('f', 'ctrl')
        hucre(x, 108, 'Ara ')
        yaz(bas, s, lambda v: hucre(x, 108, 'Ara '+v))
        bas('ret')
        hucre(x, 108, '1 sonuç  '+s)
        hucre(x, 124, ad, arka=SEC)

    def geri():
        bas('f4', 'alt')
        hucre(tx, ty, 'Terminal', arka=vurgu)

    tx, ty = (200, 132) if arm else r.baslik(1, *boy)
    x, y = (104, 68) if arm else r.baslik(2, *boy)
    hucre(tx, ty, 'Terminal', arka=vurgu)
    assert kare()[:2] == boy, (kare()[:2], boy)
    yaz(bas, 'echo a')
    bas('ret')
    hucre(tx, ty+(56 if arm else 72), 'a')
    yaz(bas, 'zzz')
    bas('ret')
    hucre(tx, ty+(56 if arm else 104), 'boru komutu bilinmiyor' if arm else 'Komutlar')
    print('Terminal OK', flush=True)
    if not arm and boy == (1920, 1080):
        bas('right', 'alt')
        hucre(tx+8, ty, 'Terminal', arka=vurgu)
        bas('left', 'alt')
        hucre(tx, ty, 'Terminal', arka=vurgu)
    ac('Dosyalar')
    baslik('Dosyalar')
    if arm:
        ara(TR, AD)
        bas('ret')
    else:
        ac('BELGE/')
        ac(AD)
    duzenle(bas, hucre, arm, boy)
    baslik('Dosyalar')
    print('Düzenle OK', flush=True)
    if arm:
        ara('bozuk', 'bozuk.png')
        bas('ret')
        hucre(x, 108, 'Resim açılamadı')
        ara('resim', 'resim.png')
        bas('ret')
    else:
        ac('bozuk.png')
        hata(3, 'Resim açılamadı')
        bas('f4', 'alt')
        baslik('Dosyalar')
        ac('resim.png')
    hucre(x+16, y+(8 if arm else 32), 'Görüntüleyici', arka=vurgu)
    sol, ust, gen, yuk = r.tuval(*boy)
    sx, sy = (663, 403) if arm else (sol+gen-1, ust+yuk-1)
    i = 3*(boy[0]*sy+sx)
    bekle('Son PNG pikseli', lambda: kare()[2][i:i+3],
          lambda v: v == duvar_ornekleri()[0][2][-1][-1])
    resim_denetle(kare()[2], 'aarch64' if arm else 'x86_64', *boy)
    bas('f4', 'alt')
    baslik('Dosyalar')
    geri()
    print('Dosyalar, Görüntüleyici OK', flush=True)
    ac('Ayarlar')
    baslik('Ayarlar')
    for i, olcek in enumerate([1, 2, 1]):
        if arm:
            hucre(x, y+24, f'Yazı {olcek}', arka=SEC, olcek=olcek)
        else:
            renk = dict(olcek=olcek, on=r.BEYAZ, arka=r.SECIM)
            sutun = min(30, (en-16)//(16*olcek))
            hucre(x+8*olcek, 160+4*olcek, 'Yazı', **renk)
            hucre(x+8*sutun*olcek, 160+4*olcek, f'{olcek}x  F2', **renk)
        if i < 2:
            bas('ret' if arm else 'f2')
    for _ in range(2):
        bas('down')
    bas('ret')
    yaz(bas, '/yok', (lambda s: hucre(x, 220, s, arka=SEC)) if arm else None)
    bas('ret')
    if arm:
        hucre(x, y+152, 'Resim açılamadı')
    else:
        hata(2, 'Resim açılamadı')
    if not arm and boy == (2560, 1440):
        for _ in range(5):
            bas('down')
        hucre(x+8, 342, 'Ekran', **renk)
        hucre(x+240, 342, '2560x1440', **renk)
        bas('right')
        hucre(x, 160+47*16, 'Seçim: 1024x768', arka=r.ALT)
        bas('ret')
        hucre(336, 334, 'Yeni ekran kipi kalsın mı?', arka=r.BOLME, on=r.BEYAZ)
        assert kare()[:2] == (1024, 768)
        bas('esc')
        # Kip küçülünce açık pencereler 1024×744 alana sığdırılır.
        tx, ty = 8, 8
        hucre(8, 720, 'Önceki ekran kipi geri geldi', arka=r.ALT)
        assert kare()[:2] == boy
    geri()
    ac('Görev yöneticisi')
    baslik('Görev yöneticisi')
    if arm:
        hucre(x, 108, 'Serbest ')
        bas('f2')
        hucre(x, 108, 'Ağ bayt ')
        bas('delete')
        hucre(x, 140, 'Sayaçlar salt okunur')
    else:
        hucre(x, 192, 'PID   Durum  Dilim Surec', alt_cizgi=True)
        bas('f2')
        hucre(x+8*min(79, (en-16)//16), 352, 'Bellek %  10 dk')
        bas('tab')
        bas('delete')
        hata(2, 'Masaüstü bu listeden sonlandırılamaz')
    geri()
    print('Ayarlar, Görev yöneticisi OK', boy, flush=True)


def arm_kos(w, boy):
    with kabuk_ac(w/'vm', ramfb_eski.imaj().resolve(), True,
                  dosyalar=fikstur(*boy), ek=EK) as (c, q, _):
        c.yaz(b'baslat masaustu oturum\n')
        hazir = arm_hazir(c)[0]
        print(hazir, flush=True)
        assert hazir == ('MASAUSTU HAZIR %dx%d' % boy).encode()
        kare, hucre = piksel_kahini(w, c, q)
        bas = partial(tus, q)

        def ac(ad):
            bas({'Dosyalar': 'f2', 'Ayarlar': 'f1', 'Görev yöneticisi': 'f4'}[ad])

        senaryo(bas, hucre, kare, boy, True, ac)
        c.yaz(b'q')
        c.bekle(ISTEM)
        c.komut('cat /ev/'+AD, (TR+'not\n').encode())


def x86_kos(w, boy):
    nvme, veri = kurulu_imaj(w)
    sata = imaj(w, 'kucuk.img', 32*2048)
    dosyalar = fikstur(*boy)
    # Üç GOP kipinde fiziksel hücreleri tek tek karşılaştır.
    dosyalar['ayarlar']['sistem.cfg'] += b'arayuz_olcegi=100\n'
    dosyalar['belge'] = dosyalar.pop('')
    dosyalar[''] = {}
    dosyalar['']['masaustu.elf'] = (w/'masaustu.elf').read_bytes()
    veri_yukle(w, veri, dosyalar)
    with boot(w, nvme, nvme, sata, **{**ACILIS, 'ag_aygitlari': ('-nic', 'none')},
              gop_coz=boy) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        konum = baslat(c)
        bas = partial(tus_vur, c)
        hucre = partial(uygulama_hucre, c)

        def kare():
            return screendump(q.f, w/'ekran.ppm', q.response)

        secim = -1

        def ac(ad):
            nonlocal secim
            if ad in ('Dosyalar', 'Ayarlar', 'Görev yöneticisi'):
                bas('f1', 'alt')
                for _ in range({'Dosyalar': 1, 'Ayarlar': 3, 'Görev yöneticisi': 2}[ad]):
                    bas('down')
                # Satırın tamamı, etiketin iki yanındaki boşluklar dahil.
                if ad == 'Dosyalar':
                    for i, etiket in enumerate(('Terminal', 'Dosyalar', 'Düzenle', 'Görüntüleyici',
                                                 'Ayarlar', 'Hesap makinesi', 'Görev yöneticisi')):
                        hucre(12, boy[1]-345+26*i, ' '+etiket.ljust(17),
                              arka=r.SECIM if i == 1 else r.BOLME, on=r.BEYAZ)
                bas('ret')
            else:
                y, _ = hucre(280, 176, ad, satirlar=7, on=r.DIZIN if ad.endswith('/') else r.ON)
                if boy == (1920, 1080):
                    hedef = (y-176)//16
                    for _ in range(abs(hedef-secim)):
                        bas('tab' if hedef > secim else 'up')
                    hucre(280, y, ad, on=r.BEYAZ, arka=r.SECIM)
                    secim = -1 if ad.endswith('/') else hedef
                    bas('ret')
                    return
                git(c, 292, y+6)
                cift_tikla(c)
                # İmleç en büyük PNG tuvaline ve hata kutusuna girmesin.
                git(c, 64, 640)

        senaryo(bas, hucre, kare, boy, False, ac)
        kapat(c, konum)
        c.shutdown()
    fat = Fat(veri.read())
    assert fat.get('/BELGE/'+AD) == (TR+'not').encode()


if __name__ == '__main__':
    for boy in KIPLER:
        with TemporaryDirectory(dir='build', prefix='k89-') as tmp:
            w = Path(tmp).resolve()
            if sys.argv[1] == 'aarch64':
                arm_kos(w, boy)
            else:
                cekirdek_derle(w, sys.argv[2], CEKIRDEK)
                derle(sys.argv[2], Path('test/kullanici/masaustu.kem'), w/'masaustu.elf')
                x86_kos(w, boy)
