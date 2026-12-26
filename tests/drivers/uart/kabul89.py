"""H6, aynı FAT girdisi ve metin düzenleme dizisiyle GOP ve RAMFB kabulü."""
from functools import partial
from pathlib import Path
import ramfb_eski
from tempfile import TemporaryDirectory
import sys

from arm_ramfb_kahin import kabuk_ac
from arm_kabuk_parite import ISTEM
from dalga43_arm import EK, tus, piksel_kahini
from dalga43_masaustu import (ACILIS, CEKIRDEK, acilis_konsolu, baslat, boot, cekirdek_derle,
                              derle, dugme_bekle, git, imaj, kapat, kurulu_imaj, tus_vur,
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
ODAK, SEC, DURUM = 0x326fb2, 0x285482, 0x223249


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


def duzenle(bas, hucre, arm):
    x, y, alt, renk = (120, 100, 116, SEC) if arm else (104, 108, 220, DURUM)
    hucre(x, y-24, 'Düzenle', arka=ODAK)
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
        hucre(x, alt, sonuc, arka=renk)
    if not arm:
        hucre(x, y, TR, arka=ODAK)
    bas('s', 'ctrl')
    hucre(x, alt, 'Kaydedildi', arka=renk)
    bas('f4', 'alt')


def senaryo(bas, hucre, kare, boy, arm, ac):
    def baslik(ad):
        hucre(x, y, ad, arka=ODAK)

    def ara(s, ad):
        bas('f', 'ctrl')
        hucre(x, 108, 'Ara ')
        yaz(bas, s, lambda v: hucre(x, 108, 'Ara '+v))
        bas('ret')
        hucre(x, 108, '1 sonuç  '+s)
        hucre(x, 124, ad, arka=SEC)

    def geri():
        bas('f4', 'alt')
        hucre(tx, ty, 'Terminal', arka=ODAK)

    tx, ty = (200, 132) if arm else (72, 68)
    x, y = (104, 68) if arm else (88, 76)
    hucre(tx, ty, 'Terminal', arka=ODAK)
    assert kare()[:2] == boy, (kare()[:2], boy)
    yaz(bas, 'echo a')
    bas('ret')
    hucre(tx, ty+(56 if arm else 40), 'a')
    yaz(bas, 'zzz')
    bas('ret')
    hucre(tx, ty+(56 if arm else 72), 'boru komutu bilinmiyor' if arm else 'Komutlar')
    print('Terminal OK', flush=True)
    if not arm and boy == (1920, 1080):
        bas('right', 'alt')
        hucre(tx+8, ty, 'Terminal', arka=ODAK)
        bas('left', 'alt')
        hucre(tx, ty, 'Terminal', arka=ODAK)
    ac('Dosyalar')
    baslik('Dosyalar')
    if arm:
        ara(TR, AD)
        bas('ret')
    else:
        ac('BELGE/')
        ac(AD)
    duzenle(bas, hucre, arm)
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
        hucre(104, 108, 'Resim açılamadı')
        bas('f4', 'alt')
        baslik('Dosyalar')
        ac('resim.png')
    hucre(x+16, y+8, 'Görüntüleyici', arka=ODAK)
    sx, sy = (663, 403) if arm else (359, 227)
    i = 3*(boy[0]*sy+sx)
    bekle('Son PNG pikseli', lambda: kare()[2][i:i+3],
          lambda v: v == duvar_ornekleri()[0][2][-1][-1])
    resim_denetle(kare()[2], 'aarch64' if arm else 'x86_64', boy[0])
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
            hucre(x, y+24, f'Yazı {olcek}x  F2', olcek=olcek)
        if i < 2:
            bas('ret' if arm else 'f2')
    for _ in range(2 if arm else 3):
        bas('down')
    bas('ret')
    yaz(bas, '/yok', (lambda s: hucre(x, 220, s, arka=SEC)) if arm else None)
    bas('ret')
    hucre(x, y+152, 'Resim açılamadı')
    if not arm and boy == (2560, 1440):
        for _ in range(5):
            bas('down')
        hucre(x, 212, 'Ekran: 2560x1440', arka=ODAK)
        bas('right')
        hucre(x, 228, 'Seçim: 1024x768')
        bas('ret')
        hucre(x, 228, 'Enter Onayla / Esc Geri al')
        assert kare()[:2] == (1024, 768)
        bas('esc')
        hucre(x, 228, 'Önceki ekran kipi geri geldi')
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
        hucre(x, 132, 'PID   Durum Dilim  Surec')
        bas('f2')
        hucre(360, 292, 'Bellek %  10 dk')
        bas('tab')
        bas('delete')
        hucre(88, 276, 'Masaüstü bu listeden sonlandırılamaz')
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
                        hucre(8, ((boy[1]-16)//16-13+i)*16, ' '+etiket.ljust(17),
                              arka=ODAK if i == 1 else 0x384c65)
                bas('ret')
            else:
                y, _ = hucre(168, 116, ad, satirlar=7, on=0x55ffff if ad.endswith('/') else 0xe6eef5)
                if boy == (1920, 1080):
                    hedef = (y-116)//16
                    for _ in range(abs(hedef-secim)):
                        bas('tab' if hedef > secim else 'up')
                    hucre(168, y, ad, on=0x55ffff if ad.endswith('/') else 0xe6eef5, arka=ODAK)
                    secim = -1 if ad.endswith('/') else hedef
                    bas('ret')
                    return
                git(c, 180, y+6)
                for _ in range(2):
                    dugme_bekle(c, True)
                    dugme_bekle(c, False)
                git(c, 800, 640)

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
