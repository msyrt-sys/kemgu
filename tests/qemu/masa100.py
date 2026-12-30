"""H6 iş akışları. Gerçek PS/2 olayları, QMP kareleri ve kapalı FAT bölümü."""
import gorunum139
import argparse
import shutil
from pathlib import Path
from time import monotonic_ns
import re
from io import BytesIO
from functools import partial
from tempfile import TemporaryDirectory

from PIL import Image
from dalga12_fat import Fat
from kabuk100 import seri_komut
from seri_akis import SeriAkis
from dalga43_masaustu import (ACILIS, CEKIRDEK, acilis_konsolu, ayar_kos, baslat, boot,
                              cekirdek_derle, derle, duvar_ornekleri, imaj, kapat,
                              kurulu_imaj, piksel_alani, screendump, surukle, tikla,
                              uygulama_hucre as hucre, veri_yukle)
from surec_kahin import SurecConsole

from gorunum139 import ODAK, ALT
TR = 'ğüşıöçİ'
KAYNAK = bytes(range(256))*7
PNG, _, BOZUK = duvar_ornekleri()


def jpeg():
    # Dört sabit 8×8 gri blok. Tek renkli JPEG, yakınlaştırma hatasını gizler.
    gri = (32, 96, 160, 224)
    resim = Image.frombytes('L', (32, 8), bytes(g for g in gri for _ in range(8))*8)
    b = BytesIO()
    resim.save(b, 'JPEG', quality=100)
    return b.getvalue(), [[bytes([g])*3 for g in gri]]


def goruntu(c, ad):
    g, y, v = screendump(c.q.f, c.w/'kare.ppm', c.q.response)
    Image.frombytes('RGB', (g, y), v).save(c.w/f'{ad}.png')
    print(ad, 'OK', flush=True)


def menu(c, ad, adim):
    c.vurus('f1', 'alt')
    for _ in range(adim):
        c.vurus('down')
    c.vurus('ret')
    hucre(c, *gorunum139.baslik(2), ad, arka=ODAK)


def kaydirma_olc(mimari, bas, denetle):
    baslangic = monotonic_ns()
    bas('pgup')
    denetle('gecmis 994')
    print(mimari, '1002 → 994 ms', (monotonic_ns()-baslangic)/1e6, flush=True)


# kxs_yer ve KG_ELF_ALT/UST: on tablo ve yeni ELF penceresi.
# python3 -c 'print(10+(0x55000000-0x54200000)//4096)' → 3594
COCUK_SAYFA = 10 + (0x55000000-0x54200000)//4096


def kullanilabilir(c, bos):
    # ks_birak son çocuğun temiz bloğunu bit eşleminde tahsisli tutar.
    # uefi_hazir_al yalnız tabanı sıfırlar, adet tek başına kanıt değildir.
    taban = c.sayi('uefi_hazir_taban')
    if not taban:
        return bos
    adet = int.from_bytes(c.mem(c.symbols['uefi_hazir_adet'], 4), 'little')
    assert taban % 4096 == 0 and adet == COCUK_SAYFA, (taban, adet)
    return bos + adet


def terminal_bellek(c, mimari, yuk):
    bos = c.bos_cerceve()
    if mimari == 'ARM64':
        return bos
    from dalga43_profil import surec_sayfalari
    sayfalar = list(surec_sayfalari(c))
    masa = c.sayi('ksv_ekran_sahibi')
    diger = [(pid, durum, kok) for pid, durum, kok in sayfalar if pid != masa]
    assert len(sayfalar) == 1 + int(yuk) and len(diger) == int(yuk), sayfalar
    toplam = kullanilabilir(c, bos)
    if yuk:
        pid, durum, kok = diger[0]
        assert pid == c.sayi('kxs_pid_son') and durum in (1, 2), sayfalar
        assert kok and len({k for _, _, k in sayfalar}) == 2 and toplam == bos, sayfalar
    print('Terminal çerçeve', bos, toplam, sayfalar, flush=True)
    return toplam


def yuk_turlari(c, mimari):
    # Masaüstünün kendi yığını ilk çalıştırmada bir sayfa büyüyebilir. Sonraki turlar tam eşit olmalı: sızıntı her turda eksiltir.
    bos = terminal_bellek(c, mimari, False)
    for tur in range(4):
        c.input('calistir /ev/yuk.elf')
        hucre(c, *gorunum139.hucre(2, satir=6), 'Gorev yuku hazir')
        etkin = terminal_bellek(c, mimari, True)
        assert etkin < bos, (tur, bos, etkin)
        if mimari == 'x86':
            assert bos-etkin == COCUK_SAYFA, (tur, bos, etkin)
        c.vurus('c', 'ctrl')
        hucre(c, *gorunum139.hucre(2, satir=6), '^C')
        hucre(c, *gorunum139.hucre(2, satir=7), '> ')
        son = terminal_bellek(c, mimari, False)
        assert son == bos or (tur == 0 and son == bos-1), (tur, bos, son)
        bos = son


def terminal(c, *, surukle=surukle, mimari='x86'):
    # Sağ alt köşeyi 272×216'ya getir. İçerik başlangıcı 64, alt pay 24.
    _, x, y, en, boy = gorunum139.pencere(1280, 800)
    surukle(c, x+en-1, y+boy-1, x+271, y+215)
    # 32 hücreye tek satırda sığmaz. Türkçe harf başına tek PSF hücresi.
    yazi = TR + '1234567890'*3 + TR
    c.input('echo '+yazi)
    hucre(c, *gorunum139.hucre(satir=2), yazi[:32])
    hucre(c, *gorunum139.hucre(satir=3), yazi[32:])
    c.vurus('left', 'meta_l')
    hucre(c, 8, 80, yazi)
    hucre(c, 8, 96, '> ')
    goruntu(c, 'terminal')
    # Dar pencerede geçmişe dön, seçimi komut olarak geri yapıştır.
    menu(c, 'Terminal', 0)
    _, x, y, en, boy = gorunum139.pencere(1280, 800, 2)
    surukle(c, x+en-1, y+boy-1, x+271, y+215)
    c.input('echo echo '+TR)
    for i in range(5):
        c.input('echo '+str(i))
    hucre(c, *gorunum139.hucre(2, satir=6), '4')
    c.vurus('pgup')
    hucre(c, *gorunum139.hucre(2, satir=1), 'echo '+TR)
    tx, ty = gorunum139.hucre(2, satir=1)
    surukle(c, tx+2, ty+4, tx+2+8*(4+len(TR)), ty+4)
    hucre(c, *gorunum139.hucre(2, satir=1), 'echo '+TR, on=gorunum139.IC, arka=gorunum139.ON)
    c.vurus('c', 'ctrl')
    c.vurus('v', 'ctrl')
    from piksel139 import eslesme
    from kosucu.masa120 import ciz
    komut = '> echo '+TR
    rgb = bytearray(ciz(komut, gorunum139.IC))
    rgb[48:24*len(komut)] = bytes.fromhex('829ab5')*(8*len(komut)-16)
    eslesme(c, *gorunum139.hucre(2, satir=7), 8*len(komut), 16, rgb, komut)
    c.vurus('ret')
    hucre(c, *gorunum139.hucre(2, satir=6), TR)
    c.input('calistir /ev/tarih.elf')
    hucre(c, *gorunum139.hucre(2, satir=6), 'gecmis 1002')
    hucre(c, *gorunum139.hucre(2, satir=7), '> ')
    kaydirma_olc(mimari, c.vurus, lambda s: hucre(c, *gorunum139.hucre(2, satir=6), s))
    c.vurus('pgdn')
    hucre(c, *gorunum139.hucre(2, satir=6), 'gecmis 1002')
    yuk_turlari(c, mimari)
    c.vurus('f4', 'alt')
    hucre(c, 8, 8, 'Terminal 1', arka=ODAK)
    print('Geçmiş, pano, Ctrl+C ve çerçeveler OK', flush=True)


def sec(c, ad, dizin=False):
    renk = gorunum139.DIZIN if dizin else gorunum139.ON
    y, _ = hucre(c, *gorunum139.dosya(), ad, satirlar=6, on=renk)
    if hasattr(c, "tikla"):
        c.tikla(292, y+6)
    else:
        tikla(c, 292, y+6)
    hucre(c, 280, y, ad, arka=gorunum139.SECIM, on=gorunum139.BEYAZ)


def ac(c, ad, dizin=False):
    sec(c, ad, dizin)
    c.vurus('ret')


def dosya_adimlari(islem, sec, ac_yeni, goruntu_al):
    islem('f4', 'Yeni klasör:', 'yeni')
    sec('asli.bin')
    # FAT ayrı bir dosyanın üstüne yazmayı zaten reddeder. Aynı yol ise
    # alt katmanda farklı hata verir. Her iki durumda da açık bir uyarı iste.
    islem('f6', 'Taşı hedefi:', 'asli.bin', 'Hedef zaten var')
    islem('f5', 'Kopyala hedefi:', 'dolu.bin', 'Hedef zaten var')
    goruntu_al()
    islem('f5', 'Kopyala hedefi:', 'ara.bin')
    sec('ara.bin')
    islem('f6', 'Taşı hedefi:', 'yeni/ara.bin')
    ac_yeni()
    sec('ara.bin')
    islem('f6', 'Taşı hedefi:', 'son.bin')
    sec('son.bin')
    islem('f5', 'Kopyala hedefi:', 'sil.bin')
    sec('sil.bin')


def dosyalar(c, kurulu=True):
    menu(c, 'Dosyalar', 1)
    ac(c, 'IS/', True)

    def islem(tus, istem, yol, sonuc='İşlem tamamlandı'):
        c.vurus(tus)
        hucre(c, *gorunum139.istem(), istem, arka=ALT)
        c.input(yol)
        if sonuc == 'Hedef zaten var':
            hucre(c, *gorunum139.kutu(1280, 800), sonuc, arka=gorunum139.HATA, on=gorunum139.HATA_ON)
            c.vurus('ret')
        else:
            hucre(c, *gorunum139.durum(), sonuc, arka=ALT)

    dosya_adimlari(islem, partial(sec, c), lambda: ac(c, 'yeni/', True), lambda: goruntu(c, 'dosyalar'))
    c.vurus('delete')
    hucre(c, *gorunum139.kutu(1280, 800), 'Çöpe taşınsın mı? E/H' if kurulu else 'Silinsin mi? E/H', arka=gorunum139.BOLME, on=gorunum139.BEYAZ)
    c.vurus('e')
    hucre(c, *gorunum139.durum(), 'Çöpe taşındı' if kurulu else 'İşlem tamamlandı', arka=ALT)
    c.vurus('backspace')
    hucre(c, *gorunum139.dosya(satir=0), '/ev/IS ' if kurulu else '/IS ', arka=ALT)


def degistir(vurus, gir, denetle):
    vurus('h', 'ctrl')
    for istem, s in [('Değiştir ', 'eski'), ('Yerine ', 'yeni'), ('1 Tek', '2')]:
        gir(istem, s)
    denetle('yeni', True)
    vurus('z', 'ctrl')
    denetle('eski', False)
    vurus('y', 'ctrl')
    denetle('yeni', False)
    vurus('home')
    vurus('x')
    vurus('f4', 'alt')


def duzenle(c, dosya_ac=ac):
    dosya_ac(c, 'not.txt')
    hucre(c, *gorunum139.belge(3, 1), 'ski eski')
    def denetle(sozcuk, ilk):
        if ilk:
            hucre(c, *gorunum139.durum(3), 'Değiştirilen 2', arka=ALT)
        hucre(c, *gorunum139.belge(3, 1), sozcuk[1:]+' '+sozcuk)

    degistir(c.vurus, lambda istem, metin: c.input(metin), denetle)
    hucre(c, *gorunum139.kutu(1280, 800, 3), 'Kaydetmeden kapat? E/H', arka=gorunum139.BOLME, on=gorunum139.BEYAZ)
    goruntu(c, 'duzenle')
    c.vurus('h')
    c.vurus('s', 'ctrl')
    hucre(c, *gorunum139.durum(3), 'Kaydedildi', arka=ALT)
    c.vurus('f4', 'alt')
    hucre(c, *gorunum139.baslik(2), 'Dosyalar', arka=ODAK)


def resim_adimlari(bas, kare, kaydet, bozuk):
    for veri in (PNG[2], jpeg()[1]):
        kare(veri, 1)
        bas('4', 'shift')
        kare(veri, 2)
        if veri is PNG[2]:
            kaydet()
        bas('0')
        kare(veri, 1)
        if veri is PNG[2] or bozuk:
            bas('right')


def resim(c, dosya_ac=ac):
    c.vurus('backspace')
    dosya_ac(c, 'FOTO/', True)
    dosya_ac(c, 'a.png')
    hucre(c, *gorunum139.baslik(3), 'Görüntüleyici', arka=ODAK)

    def kare(veri, z):
        def renk(x, y):
            return veri[(y+220*(z-1))*len(veri)//(440*z)][(x+392*(z-1))*len(veri[0])//(784*z)]
        piksel_alani(c, *gorunum139.tuval(1280, 800), renk, f'{z}x resim')

    resim_adimlari(c.vurus, kare, lambda: goruntu(c, 'resim'), True)
    hucre(c, *gorunum139.kutu(1280, 800, 3), 'Resim açılamadı: bozuk veya uyumsuz', arka=gorunum139.HATA, on=gorunum139.HATA_ON)
    c.vurus('ret')
    c.vurus('left')
    kare(jpeg()[1], 1)
    c.vurus('left')
    kare(PNG[2], 1)
    for ad, x, y in [('Dosyalar', 120, 104), ('Terminal', 104, 72)]:
        c.vurus('f4', 'alt')
        hucre(c, x, y, ad, arka=ODAK)
    print('PNG, JPEG, bozuk dosyadan dönüş OK', flush=True)


def klavye(c):
    # Her yeni dizinde seçim -1'den başlar. Sırayı FAT'tan varsayma.
    def tusla_ac(c, ad, dizin=False):
        renk = gorunum139.DIZIN if dizin else gorunum139.ON
        y, _ = hucre(c, *gorunum139.dosya(), ad, satirlar=6, on=renk)
        for _ in range(1+(y-176)//16):
            c.vurus('tab')
        hucre(c, 280, y, ad, arka=gorunum139.SECIM, on=gorunum139.BEYAZ)
        c.vurus('ret')

    c.input('echo '+TR)
    hucre(c, *gorunum139.hucre(satir=1), TR)
    menu(c, 'Dosyalar', 1)
    tusla_ac(c, 'IS/', True)
    c.vurus('f4')
    hucre(c, *gorunum139.istem(), 'Yeni klasör:', arka=ALT)
    c.input('yeni')
    hucre(c, *gorunum139.durum(), 'İşlem tamamlandı', arka=ALT)
    duzenle(c, tusla_ac)
    resim(c, tusla_ac)
    # Menü son seçimi korur. Dosyalar'dan üç, Ayarlar'dan iki satır ilerle.
    menu(c, 'Ayarlar', 3)
    for durum in ('açık', 'kapalı'):
        c.vurus('f4')
        hucre(c, *gorunum139.ayar(2, 8, deger=True), durum.capitalize()+'  F4')
    c.vurus('f4', 'alt')
    hucre(c, *gorunum139.baslik(), 'Terminal', arka=ODAK)
    menu(c, 'Görev yöneticisi', 2)
    c.vurus('tab')
    c.vurus('delete')
    hucre(c, *gorunum139.kutu(1280, 800), 'Masaüstü bu listeden sonlandırılamaz', arka=gorunum139.HATA, on=gorunum139.HATA_ON)
    c.vurus('ret')
    c.vurus('f4', 'alt')
    hucre(c, *gorunum139.hucre(satir=1), TR)
    print('Yalnız klavye, altı uygulama OK', flush=True)


def dogrula(fat):
    fat.verify_info()

    def al(*yol):
        p = ''
        for ad in yol:
            liste = fat.get(p) if p else fat.directory(fat.root)
            bulunan, = [a for a in liste if a.casefold() == ad]
            p += '/'+bulunan
        return fat.get(p)

    assert al('is', 'asli.bin') == al('is', 'yeni', 'son.bin') == KAYNAK
    assert al('is', 'dolu.bin') == b'dokunma'
    for dizin in (al('is'), al('is', 'yeni')):
        kalan = {a.casefold() for a in dizin}
        assert 'ara.bin' not in kalan, ('taşıma', kalan)
        assert 'sil.bin' not in kalan, ('silme', kalan)
    assert al('is', 'not.txt') == ('xyeni yeni '+TR).encode(), al('is', 'not.txt')
    print('FAT kopya, taşıma, silme ve UTF-8 kayıt OK', flush=True)


def izleyici(w):
    from surec_imaj import imajlar

    usb, nvme, sata = imajlar(w, {'yuk.elf': (w/'yuk.elf').read_bytes()},
                              masaustu=(w/'masaustu.elf').read_bytes())
    with boot(w, usb[0], nvme, sata, klavye='ps2', seri_stdio=True,
              gop_coz=(1280, 800), ag_aygitlari=ACILIS['ag_aygitlari']) as (q, p, ser):
        c = SurecConsole(w, q, p, ser)
        hucre(c, *gorunum139.hucre(), '> ')
        with ser.open('rb') as f:
            f.seek(0, 2)
            seri = SeriAkis(p, f)

            def komut(satir, isaret):
                return seri_komut(seri, satir, isaret)

            def sayac(adet):
                bilgi = komut('bilgi', b'CERCEVE bos toplam')
                bos, toplam = map(int, re.search(rb'CERCEVE bos toplam (\d+) (\d+)', bilgi).groups())
                assert bos == c.bos_cerceve()
                assert f'SUREC etkin {adet}\n'.encode() in bilgi
                ag = komut('ag istatistik', b'AG ISTATISTIK eth0')
                al, ver = map(int, re.search(rb'eth0 \d+ \d+ (\d+) (\d+)', ag).groups())
                hucre(c, *gorunum139.hucre(2, satir=1), f'Bellek {(toplam-bos)*100//toplam}%')
                hucre(c, *gorunum139.hucre(2, 11, 1), f'Süreç {adet} ')
                from piksel139 import eslesme
                from kosucu.masa120 import alt_cizgili
                metin = f'Ağ bayt {al+ver} '
                eslesme(c, *gorunum139.hucre(2, 26, 2), 8*len(metin), 16, alt_cizgili(metin), metin)
                print('Kabuk ve izleyici', bos, toplam, adet, al+ver, flush=True)
                return kullanilabilir(c, bos)

            menu(c, 'Görev yöneticisi', 6)
            ilk = sayac(1)
            c.vurus('tab', 'alt')
            c.input('calistir /diskler/usb0p2/bin/yuk.elf')
            hucre(c, *gorunum139.hucre(satir=1), 'Gorev yuku hazir', satirlar=5)
            c.vurus('tab', 'alt')
            hucre(c, *gorunum139.hucre(2, 19, 4), 'yuk.elf')
            pid = c.sayi('kxs_pid_son')
            assert sayac(2) < ilk
            ps = komut('ps', b'yuk.elf')
            assert re.search(fr'^{pid} \S+ yuk\.elf '.encode(), ps, re.M), ps
            hucre(c, *gorunum139.hucre(2, satir=4), f'{pid:4} ')
            tikla(c, 152, 229)
            c.vurus('delete')
            hucre(c, *gorunum139.kutu(1280, 800), f'PID {pid} sonlandırılsın mı?', arka=gorunum139.BOLME, on=gorunum139.BEYAZ)
            goruntu(c, 'izleyici')
            c.vurus('ret')
            hucre(c, *gorunum139.durum(), 'Sonlandırma istendi', arka=ALT)
            hucre(c, *gorunum139.hucre(2, 19, 4), '       ')
            assert sayac(1) == ilk
            assert b'yuk.elf' not in komut('ps', b'MASAUSTU')
            komut('masaustu kapat', b'cikis=0]')
        c.expected = c.output()
        c.shutdown()


def pencere_girdileri(c, *, tikla, surukle):
    def odak(no, x=None, y=None):
        if x is None:
            x, y = 96+16*(no-1), 64+32*((no-1)%6)
        hucre(c, x+8, y+8, f'Terminal {no}', arka=ODAK)

    def kenar(x, y, g, h):
        renk = bytes.fromhex('72839a')
        for i, j in ((x, y+20), (x+g-1, y+20), (x+g-8, y+h-1)):
            piksel_alani(c, i, j, 1, 1, lambda *_: renk, f'Kenar {i},{j}')

    # Fareyle başlat, odağı değiştir, taşı, kenara döşe ve kapat.
    tikla(c, 40, 787)
    hucre(c, 20, 455, 'Terminal', arka=gorunum139.SECIM, on=gorunum139.BEYAZ)
    tikla(c, 45, 463)
    odak(2)
    tikla(c, 104, 114)
    odak(1)
    tikla(c, 904, 124)
    odak(2)
    surukle(c, 148, 106, 248, 206)
    odak(2, 212, 196)
    surukle(c, 248, 206, 1279, 330)
    odak(2, 640, 0)
    kenar(640, 0, 640, 776)
    tikla(c, 1268, 12)
    odak(1)
    # Klavye kısayolları ve asgari boyuta sürükleme.
    menu(c, 'Terminal 2', 0)
    c.vurus('tab', 'alt')
    odak(1)
    c.vurus('tab', 'alt')
    odak(2)
    c.vurus('right', 'alt')
    odak(2, 120, 96)
    surukle(c, 919, 631, 80, 65)
    kenar(120, 96, 256, 216)
    c.vurus('left', 'meta_l')
    odak(2, 0, 0)
    kenar(0, 0, 640, 776)
    c.vurus('f4', 'alt')
    odak(1)
    return odak


def pencere(c, *, tikla=tikla, surukle=surukle):
    odak = pencere_girdileri(c, tikla=tikla, surukle=surukle)
    for i in range(2, 11):
        c.vurus('f1', 'alt')
        c.vurus('ret')
        odak(i)
    for i in range(9, 0, -1):
        c.vurus('f4', 'alt')
        odak(i)
    print('İki giriş yolu, 256×216, kenarlar, on pencere OK', flush=True)
    ilk = c.bos_cerceve()
    for i in range(100):
        menu(c, 'Terminal 2', 0)
        c.vurus('f4', 'alt')
        odak(1)
        if (i+1) % 10 == 0:
            son = c.bos_cerceve()
            print('Pencere turu', i+1, ilk, son, flush=True)
            assert son == ilk, (i+1, ilk, son)


def ekran_denetle(c, tur, ac, dokun):
    from dalga43_masaustu import piksel_kontrol

    def kis(renk):
        return int.from_bytes(bytes(x*75//100 for x in renk.to_bytes(3, 'big')), 'big')

    renk = dict(on=kis(gorunum139.ON), arka=kis(gorunum139.IC))
    if not tur:
        ac(c)
        # Geçersiz süre bütün kaydı reddettirmeli.
        hucre(c, *gorunum139.ayar(2, 9, deger=True), '%100  F5')
        hucre(c, *gorunum139.ayar(2, 10, deger=True), '300 sn  F6')
        dokun(c, 144, 380)
        hucre(c, *gorunum139.ayar(2, 8, deger=True), 'Açık  F4', on=gorunum139.BEYAZ, arka=gorunum139.SECIM)
        c.vurus('f7')
        hucre(c, *gorunum139.ayar(2, 11, deger=True), '350 ms  F7')
        c.vurus('f8')
        hucre(c, *gorunum139.ayar(2, 12, deger=True), '25 Hz  F8')
        c.vurus('f6')
        hucre(c, *gorunum139.ayar(2, 10, deger=True), '60 sn  F6')
        c.vurus('f5')
    else:
        # Oturum kaydı açık Ayarlar penceresini de geri getirir.
        hucre(c, *gorunum139.baslik(2), 'Ayarlar', on=renk['on'], arka=kis(ODAK))
    for y, metin in [(376, 'Açık  F4'), (400, '%75  F5'), (424, '60 sn  F6'),
                     (448, '350 ms  F7'), (472, '25 Hz  F8')]:
        secim = dict(on=kis(gorunum139.BEYAZ), arka=kis(gorunum139.SECIM))
        hucre(c, 360, y, metin, **(secim if y == 376 and not tur else renk))
    zemin = gorunum139.duvar_rengi(160)
    piksel_kontrol(c, [(914, 160, kis((zemin & 0xfefefe) >> 1)), (918, 160, kis(zemin))])
    if tur:
        # Önce kayıtlı 60 saniyeyi okuduk. Şimdi en kısa süreyi
        # seçip gerçek kararma ve tuşla uyanmayı ekran üzerinden ölç.
        for sn in (15, 5):
            c.vurus('f6')
            hucre(c, *gorunum139.ayar(2, 10, deger=True), f'{sn} sn  F6', **renk)
        piksel_kontrol(c, [(99, 77, 0), (200, 157, 0), (918, 160, 0), (950, 650, 0)])
        c.vurus('spc')
        hucre(c, *gorunum139.ayar(2, 10, deger=True), '5 sn  F6', **renk)
        print('Boşta kararma ve uyanma OK', flush=True)


def ekran_ayari(w, nvme, sata, veri):
    from dalga43_masaustu import KOMUT, ayar_dosyasi, ayarlar_ac

    veri_yukle(w, veri, {
        'ayarlar': {'sistem.cfg': b'ekran=1280x800\ntekrar_gecikme=200\n',
                    'ekran': bytes([75, 0])},
        '': {'masaustu.elf': (w/'masaustu.elf').read_bytes()}})
    for tur in range(2):
        with boot(w, nvme, nvme, sata, **{**ACILIS, 'ag_aygitlari': ('-nic', 'none')},
                  gop_coz=(1280, 800)) as (q, p, ser):
            c = acilis_konsolu(w, q, p, ser)
            if not tur:
                konum = baslat(c)
            else:
                konum = len(c.output())
                c.input(KOMUT)
            ekran_denetle(c, tur, ayarlar_ac, tikla)
            kapat(c, konum)
            c.shutdown()
        fat = Fat(veri.read())
        assert ayar_dosyasi(fat, 'ekran') == bytes([75, 1 if tur else 12])
        assert b'tekrar_hizi=25\n' in ayar_dosyasi(fat, 'sistem.cfg')
        print('Ekran ve tekrar ayarları OK', tur+1, flush=True)


def hazirla(w, derleyici):
    cekirdek_derle(w, derleyici, CEKIRDEK)
    shutil.copyfile('tests/drivers/ekran/dalga36_terminal_konuk.kem.in', w/'tarih.kem')
    derle(derleyici, w/'tarih.kem', w/'tarih.elf')
    derle(derleyici, Path('test/kullanici/masaustu.kem'), w/'masaustu.elf')
    derle(derleyici, Path('tests/qemu/uygulama/masa170.kem'), w/'yuk.elf')


def kos(w, secim, *, yalniz_resim=False):
    if secim == 'izle':
        return izleyici(w)
    nvme, veri = kurulu_imaj(w)
    sata = imaj(w, 'kucuk.img', 32*2048)
    if secim == 'ekran':
        return ekran_ayari(w, nvme, sata, veri)
    if secim == 'ayar':
        yol = w/'ayar.ppm'
        ayar_kos(w, nvme, sata, veri, w/'masaustu.elf', yol)
        Image.open(yol).save(w/'ayarlar.png')
        return
    kok = {ad: (w/ad).read_bytes() for ad in ('masaustu.elf', 'yuk.elf')}
    if secim == 'terminal':
        kok['tarih.elf'] = (w/'tarih.elf').read_bytes()
    if secim in ('dosya', 'klavye'):
        del kok['yuk.elf']
    dizinler = {'ayarlar': {'sistem.cfg': b'ekran=1280x800\n'}}
    if secim in ('dosya', 'klavye'):
        dizinler.update({
            'is': {'asli.bin': KAYNAK, 'dolu.bin': b'dokunma', 'not.txt': ('eski eski '+TR).encode()},
            'foto': {'a.png': PNG[1], 'b.jpeg': jpeg()[0], 'c.png': BOZUK[1]},
        })
    dizinler[''] = kok
    veri_yukle(w, veri, dizinler)
    with boot(w, nvme, nvme, sata, **{**ACILIS, 'ag_aygitlari': ('-nic', 'none')},
              gop_coz=(1280, 800)) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        baslangic = monotonic_ns()
        konum = baslat(c)
        print('x86 masaüstü açılış ms', (monotonic_ns()-baslangic)/1e6, flush=True)
        if secim == 'pencere':
            pencere(c)
        elif secim == 'klavye':
            klavye(c)
        elif secim == 'terminal':
            terminal(c)
        elif secim == 'dosya':
            if yalniz_resim:
                menu(c, 'Dosyalar', 1)
                ac(c, 'IS/', True)
            else:
                dosyalar(c)
                duzenle(c)
            resim(c)
        kapat(c, konum)
        c.shutdown()
    if secim == 'dosya' and not yalniz_resim:
        dogrula(Fat(veri.read()))
    if secim == 'klavye':
        fat = Fat(veri.read())
        fat.verify_info()
        assert 'yeni' in {ad.casefold() for ad in fat.get('/IS')}
        assert fat.get('/IS/not.txt') == ('xyeni yeni '+TR).encode()


def katman(kok, ad):
    # Derleme tek kez. Her açılışın VARS dosyası, FAT imajları ve QMP soketi ayrı.
    w = kok/ad
    w.mkdir()
    shutil.copytree(kok/'esp', w/'esp')
    for dosya in ('k.elf', 'masaustu.elf', 'yuk.elf', 'tarih.elf'):
        shutil.copyfile(kok/dosya, w/dosya)
    return w


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('derleyici')
    p.add_argument('isler', nargs='*', default=['terminal', 'dosya', 'ayar', 'izle'])
    p.add_argument('--gorsel', type=Path)
    a = p.parse_args()
    with TemporaryDirectory(dir='build', prefix='m100-') as tmp:
        kok = Path(tmp).resolve()
        hazirla(kok, a.derleyici)
        for islem in a.isler:
            if islem not in ('terminal', 'dosya', 'ayar', 'izle', 'pencere', 'ekran', 'klavye'):
                p.error(islem)
            w = katman(kok, islem)
            kos(w, islem)
            if a.gorsel:
                a.gorsel.mkdir(exist_ok=True, parents=True)
                for yol in w.glob('*.png'):
                    shutil.copyfile(yol, a.gorsel/yol.name)


if __name__ == '__main__':
    main()
