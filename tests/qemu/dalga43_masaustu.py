"""Kurulu KEMGU masaüstünün QMP ve FAT kapıları."""

import gorunum139
import argparse
from calendar import Calendar
from io import BytesIO
import math
import os
from pathlib import Path
import re
from statistics import median
import struct
from time import perf_counter
import wave
import zlib

from bekle import bekle, tik_bekle
from dalga12_fat import Fat
from dalga12_kahin import RTC, boot, screendump, wait_for
from dalga33_pencere_kahin import fare_olayi, git
from duzenle_kahin import yaz
from dalga41_kur_qemu import acilis_konsolu, imaj, komut, veri_yukle
from dalga42_masaustu_kahin import dugme_bekle, duvar_ornekleri, tus_bekle, tus_vur, uygulama_hucre
from dalga43_surec import CEKIRDEK, cekirdek_derle
from girdi15_kahin import tekrar
from masa_eslik import arama_kontrol, kilit_kontrol
from psf_kahin import font_yukle, glif_ciz, gri_metin
from surec_elf import derle
from surec_imaj import kurulu_imaj, kurulu_esp, usb_hazirla


KOMUT = 'baslat /ev/masaustu.elf oturum'
AG = ('-netdev', 'user,id=ag,restrict=on', '-device', 'e1000,netdev=ag')
ACILIS = dict(acilis='nvme', xhci=False, klavye='ps2', ag_aygitlari=AG)
USB_ACILIS = dict(acilis='usb', xhci=True, nvme_takili=False, klavye='ps2')


def tikla(c, x, y):
    git(c, x, y)
    dugme_bekle(c, True)
    dugme_bekle(c, False)
    git(c, 1180, 640)


def ayarlar_ac(c):
    tus_vur(c, 'f1', 'alt')
    for _ in range(4):
        tus_vur(c, 'down')
    tus_vur(c, 'ret')


def ayar_dosyasi(fat, ad):
    kok = next(a for a in fat.directory(fat.root) if a.casefold() == 'ayarlar')
    dosya = next((a for a in fat.get(f'/{kok}') if a.casefold() == ad), None)
    assert dosya is not None, f'{ad} dosyası kalıcı diskte yok'
    return fat.get(f'/{kok}/{dosya}')


def kapat(c, konum, *, esc=True):
    if esc:
        c.vurus('esc')
    c.expected = bekle('Masaüstü çıkışı', c.output, lambda s: re.fullmatch(
        rb'(?:DHCP OK\n)?\[masaustu\.elf pid=\d+ cikis=0\]\nKABUK_HAZIR\n', s[konum:]),
        surec=c.p)
    c.akis += '> ' + KOMUT + '\n' + c.expected[konum:].decode()


def baslat(c, *, us=False, olcek=1, acik=False):
    konum = len(c.output())
    if us:
        for kod in ('b', 'a', 's', 'l', 'a', 't', 'spc', 'slash', 'e', 'v', 'slash',
                    'm', 'a', 's', 'a', 'u', 's', 't', 'u', 'dot', 'e', 'l', 'f',
                    'spc', 'o', 't', 'u', 'r', 'u', 'm', 'ret'):
            c.vurus(kod)
    else:
        c.input(KOMUT)
    renkler = dict(on=0x101820, arka=0xf2f5f8) if acik else {}
    uygulama_hucre(c, *gorunum139.hucre(), '> ', olcek=olcek, **renkler)
    return konum


def ayar_kos(w, nvme, sata, veri, elf, ornek):
    _, png, rgb = duvar_ornekleri()[0]
    veri_yukle(w, veri, {'ayarlar': {'sistem.cfg': b'ekran=1280x800\n'},
                        '': {'masaustu.elf': elf.read_bytes(), 'duvar.png': png}})

    def satir(c, i, metin, *, olcek=1, on=gorunum139.ON, arka=gorunum139.IC):
        # 98 sütun, yazı iki katken 49 sütun. İlk değer alanı 30 veya 24 hücrede.
        x, y = (gorunum139.hucre(2, satir=i) if i >= 27
                else gorunum139.ayar(2, i, olcek, deger=True))
        return uygulama_hucre(c, x, y, metin, on=on, arka=arka, olcek=olcek)

    def sec(c, i, olcek=1):
        x, y = gorunum139.ayar(2, i, olcek)
        tikla(c, x+2, y+8*olcek)

    def duvar(c):
        x, y = 1000, 500
        piksel = int.from_bytes(rgb[y * 3 // 776][x * 4 // 1280], 'big')
        uygulama_hucre(c, x, y, '   ', arka=piksel)

    with boot(w, nvme, nvme, sata, **ACILIS) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        konum = baslat(c)
        ayarlar_ac(c)
        satir(c, 0, '1x  F2', on=gorunum139.BEYAZ, arka=gorunum139.SECIM)
        satir(c, 3, 'Türkçe Q')
        satir(c, 5, 'DHCP')
        sec(c, 1)
        satir(c, 1, 'Açık  F3', on=gorunum139.BEYAZ, arka=gorunum139.SECIM)
        sec(c, 1)
        satir(c, 1, 'Koyu  F3', on=gorunum139.BEYAZ, arka=gorunum139.SECIM)
        sec(c, 1)
        satir(c, 1, 'Karşıt  F3', on=gorunum139.BEYAZ, arka=gorunum139.SECIM)
        uygulama_hucre(c, 1000, 500, '    ', arka=0)
        sec(c, 1)
        satir(c, 1, 'Açık  F3', on=gorunum139.BEYAZ, arka=gorunum139.SECIM)
        sec(c, 2)
        satir(c, 27, 'Yol, - (düz), boş (varsayılan)', on=0x101820, arka=0xf2f5f8)
        c.input('/ev/yok.png')
        uygulama_hucre(c, *gorunum139.kutu(1280, 800), 'Resim açılamadı', on=gorunum139.HATA_ON, arka=gorunum139.HATA)
        c.vurus('ret')
        sec(c, 2)
        c.input('/ev/duvar.png')
        duvar(c)
        sec(c, 2)
        c.input('-')
        uygulama_hucre(c, 1000, 480, '   ', arka=0xaabdc9 + (480 // 24) * 257)
        sec(c, 2)
        c.input('/ev/duvar.png')
        duvar(c)
        sec(c, 4)
        c.input('-14:01')
        uygulama_hucre(c, *gorunum139.kutu(1280, 800), 'Geçersiz ayar', on=gorunum139.HATA_ON, arka=gorunum139.HATA)
        c.vurus('esc')
        assert c.mem(c.symbols['kd_saat_dakika'], 4) == bytes(4)
        sec(c, 4)
        c.vurus('4', 'shift')
        c.input('03:00')
        satir(c, 4, '180 dk', on=gorunum139.BEYAZ, arka=gorunum139.SECIM)
        assert int.from_bytes(c.mem(c.symbols['kd_saat_dakika'], 4), 'little') == 180
        sec(c, 5)
        c.input('999.0.0.1/24 10.0.2.2 10.0.2.3')
        uygulama_hucre(c, *gorunum139.kutu(1280, 800), 'Geçersiz ayar', on=gorunum139.HATA_ON, arka=gorunum139.HATA)
        c.vurus('esc')
        sec(c, 5)
        c.input('10.0.2.42/24 10.0.2.2 10.0.2.3')
        satir(c, 5, 'Sabit IPv4', on=gorunum139.BEYAZ, arka=gorunum139.SECIM)
        assert c.sayi('ag_ayar_dns') == 167772675
        assert int.from_bytes(c.mem(c.sayi('ag_l3_alan') + 8, 8), 'little') == 167772714
        sec(c, 5)
        satir(c, 5, 'DHCP', on=gorunum139.BEYAZ, arka=gorunum139.SECIM)
        assert c.mem(c.symbols['ag_otomatik_adres'], 1) == b'\x01'
        sec(c, 6)
        c.input('10.0.2.42/24 10.0.2.2 10.0.2.3')
        satir(c, 5, 'Sabit IPv4', on=0x101820, arka=0xf2f5f8)
        sec(c, 3)
        satir(c, 3, 'US', on=gorunum139.BEYAZ, arka=gorunum139.SECIM)
        sec(c, 2)
        c.vurus('bracket_left')
        uygulama_hucre(c, *gorunum139.istem(), '> [', on=0x101820, arka=0xd5e0e9)
        tus_vur(c, 'esc')
        tus_vur(c, 'f2')
        satir(c, 0, '2x  F2', olcek=2, on=0x101820, arka=0xf2f5f8)
        # İlk satır yenilendiğinde alt satırlar hâlâ eski ölçekte olabilir.
        # Sekmeyle son görünür satırın ötesine gidip kaydırmayı da sına.
        for _ in range(6):
            tus_vur(c, 'tab')
        _, yol = uygulama_hucre(c, *gorunum139.ayar(2, 8, 2, deger=True, ilk=2), 'Kapalı  F4', olcek=2, on=gorunum139.BEYAZ, arka=gorunum139.SECIM)
        ornek.write_bytes(yol.read_bytes())
        tikla(c, 900, 108)
        kapat(c, konum)
        c.shutdown()

    fat = Fat(veri.read())
    assert ayar_dosyasi(fat, 'erisim') == b'23\n/ev/duvar.png'
    kayit = ayar_dosyasi(fat, 'sistem.cfg')
    assert kayit == (b'klavye=us\nsaat_dilimi=+03:00\nekran=1280x800\nag=sabit\n'
                     b'adres=10.0.2.42/24\ngecit=10.0.2.2\ndns=10.0.2.3\noturum=kapali\n'), kayit
    with boot(w, nvme, nvme, sata, **ACILIS) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        assert b'10.0.2.42' in komut(c, 'ag adres')
        konum = baslat(c, us=True, olcek=2, acik=True)
        duvar(c)
        ayarlar_ac(c)
        satir(c, 0, '2x  F2', olcek=2, on=gorunum139.BEYAZ, arka=gorunum139.SECIM)
        satir(c, 3, 'US', olcek=2, on=0x101820, arka=0xf2f5f8)
        satir(c, 4, '180 dk', olcek=2, on=0x101820, arka=0xf2f5f8)
        satir(c, 5, 'Sabit IPv4', olcek=2, on=0x101820, arka=0xf2f5f8)
        kapat(c, konum)
        c.shutdown()
    print('DALGA43 AYAR OK PNG, 3 tema, 2x, UTC+03:00, US, DHCP ve sabit IPv4; kalıcı', flush=True)


def piksel_kontrol(c, noktalar):
    yol = c.w / 'pencere-koseleri.ppm'

    def oku():
        gen, _, veri = screendump(c.q.f, yol, c.q.response)
        sonuc = []
        for x, y, _ in noktalar:
            i = (y * gen + x) * 3
            sonuc.append(int.from_bytes(veri[i:i + 3], 'big'))
        return sonuc

    bekle(f'Pencere pikselleri {noktalar}', oku, lambda v: v == [r for _, _, r in noktalar], surec=c.p)
    return yol


def surukle(c, x, y, yeni_x, yeni_y):
    git(c, x, y)
    dugme_bekle(c, True)
    git(c, yeni_x, yeni_y)
    dugme_bekle(c, False)
    git(c, 1180, 640)


def oturum_kos(w, nvme, sata, veri, elf, ornek):
    ayar = {'sistem.cfg': b'ekran=1280x800\n'}
    dizinler = {'ayarlar': ayar, '': {'masaustu.elf': elf.read_bytes()}, 'ikinci': {}}
    veri_yukle(w, veri, dizinler)
    acilis = {**ACILIS, 'ag_aygitlari': ('-nic', 'none')}
    terminal = gorunum139.pencere(1280, 800)
    _, sol, ust, en, boy = gorunum139.pencere(1280, 800, 2)
    # Büyütmeden sonra da alt kenar görev çubuğunun üstünde kalır.
    x, y, gen, yuk = sol+258, ust+96, en+72, boy+48
    kenar = gorunum139.KENAR
    konumlar = ((x, y, kenar), (x+gen-1, y+42, kenar),
                (x+40, y+yuk-1, kenar), (x-1, y+10, gorunum139.IC),
                (x+gen+8, y+42, gorunum139.duvar_rengi(y+42)),
                (x+142, y+10, gorunum139.ODAK))

    with boot(w, nvme, nvme, sata, **acilis) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        konum = baslat(c)
        c.input('cd /ev/ikinci')
        c.input('pwd')
        uygulama_hucre(c, *gorunum139.hucre(satir=2), '/ev/ikinci', satirlar=2)
        tus_vur(c, 'f1', 'alt')
        tus_vur(c, 'down')
        tus_vur(c, 'ret')
        uygulama_hucre(c, *gorunum139.baslik(2), 'Dosyalar', arka=gorunum139.ODAK)
        surukle(c, sol+32, ust+10, x+32, y+10)
        surukle(c, x+en-3, y+boy-3, x+gen-3, y+yuk-3)
        piksel_kontrol(c, konumlar)
        tus_vur(c, 'f1', 'alt')
        # Menü son seçilen Dosyalar satırından açılır.
        for _ in range(2):
            tus_vur(c, 'up')
        tus_vur(c, 'ret')
        kapat(c, konum, esc=False)
        c.shutdown()

    kayit = ayar_dosyasi(Fat(veri.read()), 'masa.dat')
    assert struct.unpack_from('<8s2Q', kayit) == (b'KEMMAS43', 2, 2)
    assert struct.unpack_from('<7Q', kayit, 24) == (*terminal, 0, 10)
    assert kayit[80:91] == b'/ev/ikinci\0'
    assert struct.unpack_from('<7Q', kayit, 24 + 1080) == (2, x, y, gen, yuk, 0, 0)
    assert len(kayit) == 2192
    assert struct.unpack_from('<Q', kayit, len(kayit) - 8)[0] == zlib.crc32(kayit[:-8])

    with boot(w, nvme, nvme, sata, **acilis) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        konum = baslat(c)
        uygulama_hucre(c, x + 8, y + 8, 'Dosyalar', arka=gorunum139.ODAK)
        yol = piksel_kontrol(c, konumlar)
        ornek.write_bytes(yol.read_bytes())
        tikla(c, *gorunum139.baslik())
        c.input('pwd')
        uygulama_hucre(c, *gorunum139.hucre(satir=1), '/ev/ikinci')
        kapat(c, konum)
        c.shutdown()

    bozuk = bytearray(kayit)
    bozuk[24 + 1080 + 8] ^= 1
    ayar['masa.dat'] = bytes(bozuk)
    veri_yukle(w, veri, dizinler)
    with boot(w, nvme, nvme, sata, **acilis) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        konum = baslat(c)
        uygulama_hucre(c, *gorunum139.baslik(1), 'Terminal 1', arka=gorunum139.ODAK)
        uygulama_hucre(c, x+gen-32, y+8, '   ', arka=gorunum139.duvar_rengi(y+8))
        c.input('pwd')
        uygulama_hucre(c, *gorunum139.hucre(satir=1), '/ev')
        kapat(c, konum)
        c.shutdown()
    print('DALGA43 OTURUM OK tür, odak, konum, boyut ve terminal dizini; bozuk kayıt varsayılana döndü', flush=True)

def cop_kos(w, nvme, sata, veri, elf, ornek):
    dosyalar = {'masaustu.elf': elf.read_bytes(), 'deneme.txt': b'kayitli dosya', 'bosalt.txt': b'silinecek'}
    ayar = {'sistem.cfg': b'ekran=1280x800\n'}
    fikstur = {'ayarlar': ayar, '': dosyalar, 'kasa': {'tanik.txt': b'alt dosya'}}
    veri_yukle(w, veri, fikstur)
    acilis = {**ACILIS, 'ag_aygitlari': ('-nic', 'none')}

    def dosyalari_ac(c):
        tus_vur(c, 'f1', 'alt')
        tus_vur(c, 'down')
        tus_vur(c, 'ret')
        uygulama_hucre(c, *gorunum139.baslik(2), 'Dosyalar', arka=gorunum139.ODAK)
        surukle(c, 349, 229, 589, 429)

    def sec(c, metin, *, dizin=False):
        on = gorunum139.DIZIN if dizin else gorunum139.ON
        y, _ = uygulama_hucre(c, *gorunum139.dosya(), metin, on=on, satirlar=19)
        tikla(c, gorunum139.dosya()[0]+3, y + 7)

    def alt(c, metin):
        if metin.endswith('E/H'):
            return uygulama_hucre(c, *gorunum139.kutu(1280, 800), metin,
                                  on=gorunum139.BEYAZ, arka=gorunum139.BOLME)
        if metin == 'Disk dolu':
            uygulama_hucre(c, *gorunum139.kutu(1280, 800), metin, on=gorunum139.HATA_ON, arka=gorunum139.HATA)
            tus_vur(c, 'esc')
            return
        return uygulama_hucre(c, *gorunum139.durum(), metin, arka=gorunum139.ALT)

    def cop_at(c, metin, *, dizin=False, beklenen='Çöpe taşındı'):
        sec(c, metin, dizin=dizin)
        tus_vur(c, 'delete')
        alt(c, 'Çöpe taşınsın mı? E/H')
        tus_vur(c, 'e')
        alt(c, beklenen)

    with boot(w, nvme, nvme, sata, **acilis) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        konum = baslat(c)
        dosyalari_ac(c)
        cop_at(c, 'deneme.txt')
        cop_at(c, 'KASA/', dizin=True)
        cop_at(c, 'bosalt.txt')
        tus_vur(c, 'f7')
        uygulama_hucre(c, *gorunum139.dosya(satir=0), 'Çöp kutusu', arka=gorunum139.ALT)
        sec(c, 'deneme.txt')
        tus_vur(c, 'f8')
        alt(c, 'Geri alındı')
        sec(c, 'KASA/', dizin=True)
        tus_vur(c, 'f8')
        alt(c, 'Geri alındı')
        _, yol = uygulama_hucre(c, *gorunum139.dosya(), 'bosalt.txt')
        ornek.write_bytes(yol.read_bytes())
        tus_vur(c, 'f9')
        alt(c, 'Çöp boşaltılsın mı? E/H')
        tus_vur(c, 'esc')
        uygulama_hucre(c, *gorunum139.dosya(), 'bosalt.txt')
        tus_vur(c, 'f9')
        tus_vur(c, 'e')
        alt(c, 'Çöp boşaltıldı')
        kapat(c, konum)
        c.shutdown()

    fat = Fat(veri.read())
    kok = {a.casefold(): a for a in fat.directory(fat.root)}
    assert fat.get('/' + kok['deneme.txt']) == b'kayitli dosya'
    assert fat.get('/' + kok['kasa'] + '/tanik.txt') == b'alt dosya'
    assert 'bosalt.txt' not in kok
    assert set(fat.get('/' + kok['.cop'])) <= {'.', '..'}

    veri_yukle(w, veri, fikstur)
    fat = Fat(veri.read())
    bos, = struct.unpack_from('<I', fat.data, fat.info * 512 + 488)
    fikstur['kasa']['dolgu.bin'] = bytes(bos * 512)
    veri_yukle(w, veri, fikstur)
    fat = Fat(veri.read())
    assert struct.unpack_from('<I', fat.data, fat.info * 512 + 488)[0] == 0
    with boot(w, nvme, nvme, sata, **acilis) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        konum = baslat(c)
        dosyalari_ac(c)
        cop_at(c, 'deneme.txt', beklenen='Disk dolu')
        uygulama_hucre(c, *gorunum139.dosya(), 'deneme.txt', on=gorunum139.BEYAZ, arka=gorunum139.SECIM, satirlar=19)
        kapat(c, konum)
        c.expected += b'UYARI gecmis disk dolu\nUYARI kapanis kaydi bulunamadi\n'
        c.shutdown()
    fat = Fat(veri.read())
    assert fat.get('/deneme.txt') == b'kayitli dosya'
    assert '.cop' not in {a.casefold() for a in fat.directory(fat.root)}
    print('DALGA43 ÇÖP OK dosya ve alt dizin geri alındı, boşaltma onaylı, dolu diskte kaynak korundu', flush=True)

def gop_kos(w, nvme, sata, veri, elf, ornek):
    cfg = {'sistem.cfg': b'ekran=1280x800\n'}
    tercih = struct.pack('<4Q', 1096, 24, 1168, 24)
    fikstur = {'ayarlar': cfg, '': {'masaustu.elf': elf.read_bytes(), '.masa_simgeleri': tercih}}
    acilis = {**USB_ACILIS, 'ag_aygitlari': ('-nic', 'none')}
    veri_yukle(w, veri, fikstur)

    def boyut(c, gen, yuk, *, geri_bas=None, olcek=1):
        yol = c.w / 'gop-kip.ppm'
        # Erken dönüş de hatadır. Önizleme boyunca çözünürlüğü izlerken
        # 6 MiB kopyalar arasında konuğa çizim fırsatı ver.
        def ornek():
            boy = screendump(c.q.f, yol, c.q.response)[:2]
            tik = c.tik() - geri_bas if geri_bas is not None else 0
            if geri_bas is not None:
                assert tik <= 1700, (tik, boy)
            return boy, tik

        _, tik = bekle(f'GOP {gen}×{yuk}', ornek, lambda v: v[0] == (gen, yuk),
                       sure=19 if geri_bas is not None else 15, surec=c.p,
                       aralik=.08 if geri_bas is not None else .01,
                       ilerleme=(lambda v: v[1]) if geri_bas is not None else None)
        if geri_bas is not None:
            print('GOP dönüş tik', tik, flush=True)
            assert 1490 <= tik <= 1700, tik
        uygulama_hucre(c, 8*olcek, gorunum139.cubuk(yuk//olcek)*olcek, ' KEMGU',
                       on=gorunum139.BEYAZ, arka=gorunum139.SECIM, olcek=olcek)
        return yol

    r = gorunum139
    # Ayarlar açılırken aldığı boyutu korur. Terminalin başlığı ikinci
    # pencerenin üstünde kalacak biçimde yalnız yatayda sürükle.
    ilk = r.pencere(1280, 800)
    _, _, ty, en, boy = ilk

    def terminal(c, gen):
        _, x, y, _, _ = r.sigdir((1, 1280-en, ty, en, boy), gen, 768-24)
        uygulama_hucre(c, x+8, y+8, 'Terminal 1', arka=r.PASIF)

    def simgeler(c, gen, olcek=1):
        # İki kayıt 1024 pikselde aynı hücreye sıkışıyor. Merhaba soldaki hücreye geçer.
        son = (gen-64-r.simge()[0])//72
        sutunlar = (son, son-1) if son <= 15 else (15, 16)
        for sutun, ad in zip(sutunlar, ('Terminal', 'Merhaba')):
            x, y = r.simge(sutun)
            _, yol = uygulama_hucre(c, x*olcek, (y+32)*olcek, ad, arka=r.duvar_rengi(y+32), olcek=olcek)
        return yol

    def durum(c, metin):
        uygulama_hucre(c, *r.durum(), metin, arka=r.ALT)

    def onay_kutusu(c):
        # Değer sütununu onay kutusu örter. Kipi onaydan sonra da oku.
        uygulama_hucre(c, *r.ayar(2, 7), 'Ekran', on=r.BEYAZ, arka=r.SECIM)
        return uygulama_hucre(c, *r.kutu(1280, 800), 'Yeni ekran kipi kalsın mı?',
                              on=r.BEYAZ, arka=r.BOLME)[1]

    def kip(c, g, h):
        tus_vur(c, 'ret')
        boyut(c, g, h)
        simgeler(c, g)
        onay_kutusu(c)
        tus_vur(c, 'ret')
        durum(c, 'Ekran kipi kaydedildi')
        uygulama_hucre(c, *r.ayar(2, 7, deger=True), f'{g}x{h}', on=r.BEYAZ, arka=r.SECIM)

    with boot(w, nvme, nvme, sata, qemu_ek=('-vga', 'none', '-device', 'VGA'), **acilis) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        konum = baslat(c)
        boyut(c, 1280, 800)
        simgeler(c, 1280)
        bx, by = r.baslik()
        surukle(c, bx, by+2, 978, by+2)
        ayarlar_ac(c)
        uygulama_hucre(c, *r.ayar(2, 7, deger=True), '1280x800')
        tus_vur(c, 'up')
        tus_vur(c, 'up')
        uygulama_hucre(c, *r.ayar(2, 7, deger=True), '1280x800', on=r.BEYAZ, arka=r.SECIM)
        # Yeni liste aynı anda tek aday gösteriyor. Altı kipin sırasını ve dönüşü doğrula.
        for ad in ('1920x1080', '640x480', '800x600', '2560x1440', '1024x768', '1280x800', '1920x1080'):
            tus_vur(c, 'right')
            durum(c, 'Seçim: '+ad)
        bas = c.tik()
        tus_vur(c, 'ret')
        boyut(c, 1920, 1080)
        onizleme = onay_kutusu(c)
        ornek.with_suffix('.onizleme.ppm').write_bytes(onizleme.read_bytes())
        assert ayar_dosyasi(Fat(veri.read()), 'sistem.cfg') == cfg['sistem.cfg']
        boyut(c, 1280, 800, geri_bas=bas)
        gecen = c.tik() - bas
        assert 1490 <= gecen <= 1700, gecen
        durum(c, 'Önceki ekran kipi geri geldi')
        assert ayar_dosyasi(Fat(veri.read()), 'sistem.cfg') == cfg['sistem.cfg']
        tus_vur(c, 'ret')
        boyut(c, 1920, 1080)
        tus_vur(c, 'esc')
        boyut(c, 1280, 800)
        durum(c, 'Önceki ekran kipi geri geldi')
        kip(c, 1920, 1080)
        terminal(c, 1920)
        for _ in range(4):
            tus_vur(c, 'right')
        durum(c, 'Seçim: 1024x768')
        tus_vur(c, 'ret')
        boyut(c, 1024, 768)
        simgeler(c, 1024)
        tus_vur(c, 'esc')
        boyut(c, 1920, 1080)
        simgeler(c, 1920)
        for _ in range(4):
            tus_vur(c, 'right')
        durum(c, 'Seçim: 1024x768')
        kip(c, 1024, 768)
        ornek.with_suffix('.simgeler.ppm').write_bytes(simgeler(c, 1024).read_bytes())
        terminal(c, 1024)
        kip(c, 1280, 800)
        kip(c, 1920, 1080)
        for _ in range(3):
            tus_vur(c, 'up')
        tus_vur(c, 'ret')
        c.vurus('4', 'shift')
        c.input('02:00')
        uygulama_hucre(c, *r.ayar(2, 4, deger=True), '120 dk', on=r.BEYAZ, arka=r.SECIM)
        yol = boyut(c, 1920, 1080)
        ornek.write_bytes(yol.read_bytes())
        kapat(c, konum)
        c.shutdown()

    fat = Fat(veri.read())
    kayit = ayar_dosyasi(fat, 'sistem.cfg')
    assert b'ekran=1920x1080\n' in kayit, kayit
    assert b'saat_dilimi=+02:00\n' in kayit, kayit
    assert fat.get('/.masa_simgeleri') == tercih
    with boot(w, nvme, nvme, sata, **acilis) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        assert b'KEMGU EFI GOP AYAR' in ser.read_bytes(), ser.read_bytes()
        assert b'GOP 1920x1080' in komut(c, 'ekran kip')
        konum = len(c.output())
        c.input(KOMUT)
        # Otomatik 2× ölçek ancak yüksek çözünürlükte yeniden açılınca
        # etkinleşir. Önce kayıtlı, sonra mantıksal alana sığan konumu ölç.
        boyut(c, 1920, 1080, olcek=2)
        kayit = ayar_dosyasi(fat, 'masa.dat')
        terminal_alan = r.sigdir((1, 1280-en, ty, en, boy), 1024, 768-24)
        assert struct.unpack_from('<4Q', kayit, 24+8) == terminal_alan[1:]
        gen, yuk = 1920//2, 1080//2
        _, tx, ty2, _, _ = r.sigdir(terminal_alan, gen, yuk//16*16-24)
        cy = (r.cubuk(yuk)+8)*2
        tikla(c, (80+176+24)*2, cy)
        uygulama_hucre(c, (tx+8)*2, (ty2+8)*2, 'Terminal 1', arka=r.ODAK, olcek=2)
        tikla(c, (80+24)*2, cy)
        simgeler(c, gen, olcek=2)
        kapat(c, konum)
        c.shutdown()

    cfg['sistem.cfg'] = b'ekran=1920x1111\n'
    veri_yukle(w, veri, fikstur)
    with boot(w, nvme, nvme, sata, gop_coz=(1280,800),
              qemu_ek=('-vga', 'none', '-device', 'virtio-vga'), **acilis) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        assert b'UYARI ayarlar varsayilan' in ser.read_bytes()
        assert b'KEMGU EFI GOP AYAR' not in ser.read_bytes()
        konum = baslat(c)
        boyut(c, 1280, 800)
        ayarlar_ac(c)
        for _ in range(2):
            tus_vur(c, 'up')
        tus_vur(c, 'ret')
        onay_kutusu(c)
        boyut(c, 1280, 800)
        tus_vur(c, 'ret')
        durum(c, 'Yeniden açınca uygulanır')
        boyut(c, 1280, 800)
        kapat(c, konum)
        c.shutdown()
    assert b'ekran=1920x1080\n' in ayar_dosyasi(Fat(veri.read()), 'sistem.cfg')
    print('DALGA43 GOP OK altı kip, süre, iptal, pencere sınırı, kalıcılık ve geçersiz kip', flush=True)


def piksel_alani(c, x, y, gen, yuk, piksel, ad, *, boyut=(1280, 800)):
    beklenen = b''.join(piksel(i, j) for j in range(yuk) for i in range(gen))
    yol = c.w / 'dalga43-alan.ppm'

    def oku():
        g, h, veri = screendump(c.q.f, yol, c.q.response)
        if (g, h) != boyut:
            return g, h
        goruntu = b''.join(veri[((y + j) * g + x) * 3:((y + j) * g + x + gen) * 3]
                           for j in range(yuk))
        if goruntu == beklenen:
            return True
        i = next(i for i in range(gen * yuk) if goruntu[i*3:i*3+3] != beklenen[i*3:i*3+3])
        return x + i % gen, y + i // gen, goruntu[i*3:i*3+3].hex(), beklenen[i*3:i*3+3].hex()

    bekle(ad, oku, lambda sonuc: sonuc is True, sure=15, surec=c.p)
    return yol


def galeri_kos(w, nvme, sata, veri, elf, ornek):
    (_, png, desen), (_, jpeg, gri), (_, bozuk, _) = duvar_ornekleri()
    veri_yukle(w, veri, {'ayarlar': {'sistem.cfg': b'ekran=1280x800\n'},
                        '': {'masaustu.elf': elf.read_bytes()},
                        'resimler': {'a.png': png, 'b.jpeg': jpeg, 'c.png': bozuk}})
    tuval = bytes.fromhex('101d2d')
    kenar = bytes.fromhex('73d6f5')

    def kucuk(c, i, resim, secili):
        def renk(x, y):
            if secili and (x in (0, 95) or y in (0, 63)):
                return kenar
            if resim is None:
                return tuval
            if resim is desen and 5 <= x < 90:
                return desen[y * 3 // 64][(x - 5) * 4 // 85]
            if resim is gri and 16 <= x < 80:
                return gri[0][0]
            return tuval

        return piksel_alani(c, 88 + i * 104, 152, 96, 64, renk, f'Galeri küçük resim {i}')

    with boot(w, nvme, nvme, sata, **ACILIS) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        konum = baslat(c)
        tus_vur(c, 'f1', 'alt')
        for _ in range(9):
            tus_vur(c, 'down')
        tus_vur(c, 'ret')
        uygulama_hucre(c, *gorunum139.yalin(2, satir=2), 'Bu dizinde PNG veya JPEG yok')
        tus_vur(c, 'l', 'ctrl')
        uygulama_hucre(c, *gorunum139.yalin(2), '   ', arka=gorunum139.PANEL)
        c.input('/ev/resimler')
        uygulama_hucre(c, *gorunum139.yalin(2, satir=1), 'a.png')
        kucuk(c, 0, desen, True)
        kucuk(c, 1, gri, False)
        kucuk(c, 2, None, False)
        piksel_alani(c, 179, 228, 362, 272,
                     lambda x, y: desen[y * 3 // 272][x * 4 // 362], 'PNG önizleme')
        tus_vur(c, '4', 'shift')
        uygulama_hucre(c, *gorunum139.yalin(2, satir=2), 'Sol/Sağ  +/-   Ctrl+L   2x')
        yol = piksel_alani(c, 88, 228, 544, 272,
                          lambda x, y: desen[(y + 136) * 3 // 544][(x + 90) * 4 // 724],
                          'PNG yakınlaştırma')
        ornek.write_bytes(yol.read_bytes())
        tus_vur(c, 'right')
        uygulama_hucre(c, *gorunum139.yalin(2, satir=1), 'b.jpeg')
        kucuk(c, 1, gri, True)
        piksel_alani(c, 224, 228, 272, 272, lambda x, y: gri[0][0], 'JPEG önizleme')
        tus_vur(c, 'right')
        uygulama_hucre(c, *gorunum139.yalin(2, satir=1), 'c.png')
        uygulama_hucre(c, *gorunum139.yalin(2, satir=2), 'Resim açılamadı')
        kucuk(c, 2, None, True)
        tus_vur(c, 'left')
        uygulama_hucre(c, *gorunum139.yalin(2, satir=1), 'b.jpeg')
        tikla(c, 126, 176)
        uygulama_hucre(c, *gorunum139.yalin(2, satir=1), 'a.png')
        tus_vur(c, 'l', 'ctrl')
        uygulama_hucre(c, *gorunum139.yalin(2), '   ', arka=gorunum139.PANEL)
        c.input('/ev')
        uygulama_hucre(c, *gorunum139.yalin(2, satir=2), 'Bu dizinde PNG veya JPEG yok')
        kapat(c, konum)
        c.shutdown()
    print('DALGA43 GALERİ OK PNG, JPEG, raf, yakınlaştırma, bozuk resim ve boş dizin')


def arama_kos(w, nvme, sata, veri, elf, ornek):
    govde = b'Dosya icerik karsiligi\n'
    veri_yukle(w, veri, {'ayarlar': {'sistem.cfg': b'ekran=1280x800\n'},
                        '': {'masaustu.elf': elf.read_bytes()},
                        'arsiv': {'a-rapor.txt': b'Baslik dosyasi\n',
                                  'b-icerik.txt': govde + b'x' * (1020 - len(govde)) +
                                  b'esik kelimesi\n'}})
    with boot(w, nvme, nvme, sata, **ACILIS) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        konum = baslat(c)
        tus_vur(c, 'f1', 'alt')
        for _ in range(10):
            tus_vur(c, 'down')
        tus_vur(c, 'ret')
        uygulama_hucre(c, *gorunum139.yalin(2), 'F2 Ad', arka=gorunum139.PANEL)
        c.input('RAPOR')
        arama_kontrol(lambda *a, **k: uygulama_hucre(c, *a, **k), 'x86_64',
                      'RAPOR', '/ev/ARSIV/a-rapor.txt')
        tus_vur(c, 'ret')
        uygulama_hucre(c, *gorunum139.belge(3, 1), 'aslik dosyasi')
        tikla(c, 357, 91)
        uygulama_hucre(c, *gorunum139.yalin(2, satir=2), '1 sonuç  RAPOR')
        tus_vur(c, 'f2')
        uygulama_hucre(c, *gorunum139.yalin(2), 'F2 İçerik', arka=gorunum139.PANEL)
        # Kök dizindeki masaustu.elf artık 1 MiB içerik tarama sınırını geçiyor.
        assert elf.stat().st_size > 1024 * 1024
        c.input('esik kelimesi')
        uygulama_hucre(c, *gorunum139.yalin(2, satir=2), '1 sonuç  Tarama sınırı  esik kelimesi')
        _, yol = uygulama_hucre(c, *gorunum139.yalin(2, satir=3), '/ev/ARSIV/b-icerik.txt', arka=gorunum139.PANEL)
        ornek.write_bytes(yol.read_bytes())
        tikla(c, 122, 155)
        uygulama_hucre(c, *gorunum139.belge(4, 1), 'osya icerik karsiligi')
        tikla(c, 357, 91)
        tus_vur(c, 'f', 'ctrl')
        uygulama_hucre(c, *gorunum139.yalin(2, satir=2), '   ', arka=gorunum139.PANEL)
        c.input('bulunmaz kelime')
        uygulama_hucre(c, *gorunum139.yalin(2, satir=2), '0 sonuç  Tarama sınırı  bulunmaz kelime')
        tus_vur(c, 'l', 'ctrl')
        uygulama_hucre(c, *gorunum139.yalin(2, satir=1), '   ', arka=gorunum139.PANEL)
        c.input('/ev/yok')
        uygulama_hucre(c, *gorunum139.yalin(2, satir=2), 'Dizin açılamadı')
        kapat(c, konum)
        c.shutdown()
    print('DALGA43 ARAMA OK ad, blok sınırında içerik, sonuçtan açma ve boş sonuç')


def etkiler_kos(w, nvme, sata, veri, elf, ornek):
    veri_yukle(w, veri, {'ayarlar': {'sistem.cfg': b'ekran=1280x800\n'},
                        '': {'masaustu.elf': elf.read_bytes()}})
    acilis = {**ACILIS, 'ag_aygitlari': ('-nic', 'none')}
    _, sol, ust, en, _ = gorunum139.pencere(1280, 800, 2)
    sag = sol+en
    # Üçüncü pencere de büyük. Gölgeyi başlık hizasında, örtülmeden ölç.
    _, yeni_x, yeni_y, _, _ = gorunum139.pencere(1280, 800, 3)
    satir = ust+16
    zemin = gorunum139.duvar_rengi(satir)
    golge = (zemin & 0xfefefe) >> 1
    with boot(w, nvme, nvme, sata, **acilis) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        konum = baslat(c)
        ayarlar_ac(c)
        uygulama_hucre(c, *gorunum139.ayar(2, 8, deger=True), 'Kapalı  F4')
        piksel_kontrol(c, [(sag+2, satir, zemin)])
        tus_vur(c, 'f4')
        uygulama_hucre(c, *gorunum139.ayar(2, 8, deger=True), 'Açık  F4')
        piksel_kontrol(c, [(sag+2, satir, golge), (sag+6, satir, zemin)])

        tus_vur(c, 'f1', 'alt')
        for _ in range(4):
            tus_vur(c, 'up')
        tus_vur(c, 'ret')
        yol = w / 'etki.ppm'

        def baslik():
            g, _, veri = screendump(q.f, yol, q.response)
            i = (yeni_y * g + yeni_x+8) * 3
            return veri[i:i+3]

        bekle('Yeni pencerenin açılış animasyonu', baslik,
              lambda s: s in (bytes.fromhex('62d3f2'), bytes.fromhex('4b8fae')), surec=p)
        bekle('Açılışın normal kenara dönmesi', baslik, lambda s: s == bytes.fromhex('72839a'), surec=p)
        piksel_kontrol(c, [(sag+2, satir, golge)])
        ornek.write_bytes(yol.read_bytes())
        kapat(c, konum)
        c.shutdown()

    assert ayar_dosyasi(Fat(veri.read()), 'erisim') == b'14\n'
    with boot(w, nvme, nvme, sata, **acilis) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        konum = len(c.output())
        c.input(KOMUT)
        piksel_kontrol(c, [(sag+2, satir, golge)])
        tikla(c, sol+8, ust+8)
        piksel_kontrol(c, [(sag+2, satir, golge)])
        tus_vur(c, 'f4')
        piksel_kontrol(c, [(sag+2, satir, zemin)])
        kapat(c, konum)
        c.shutdown()
    assert ayar_dosyasi(Fat(veri.read()), 'erisim') == b'10\n'
    print('DALGA43 ETKİLER OK gölge, kısa açılış, kapatma ve yeniden açılışta kalıcılık')


def kisayol_kos(w, nvme, sata, veri, elf, ornek):
    veri_yukle(w, veri, {'ayarlar': {'sistem.cfg': b'ekran=1280x800\n'},
                        '': {'masaustu.elf': elf.read_bytes()}})
    acilis = {**ACILIS, 'ag_aygitlari': ('-nic', 'none')}

    def panel(c, secim):
        tus_vur(c, 'f2', 'alt')
        uygulama_hucre(c, 32, 32, 'Klavye kısayolları', arka=gorunum139.PASIF)
        return uygulama_hucre(c, 32, 48, secim, arka=gorunum139.PNC_ODAK)

    with boot(w, nvme, nvme, sata, **acilis) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        konum = baslat(c)
        panel(c, 'Terminal  Alt+T')
        tus_vur(c, 'ret')
        uygulama_hucre(c, 32, 112, 'Yeni tuş birleşimine basın', arka=gorunum139.PASIF)
        tus_vur(c, 'd', 'alt')
        uygulama_hucre(c, 32, 112, 'Kısayol zaten kullanımda', arka=gorunum139.PASIF)
        tus_vur(c, 'f1', 'alt')
        uygulama_hucre(c, 32, 112, 'Bu tuş birleşimi kullanılamaz', arka=gorunum139.PASIF)
        tus_vur(c, 'y', 'ctrl', 'alt')
        _, yol = uygulama_hucre(c, 32, 48, 'Terminal  Ctrl+Alt+Y', arka=gorunum139.PNC_ODAK)
        ornek.write_bytes(yol.read_bytes())
        tus_vur(c, 'esc')
        uygulama_hucre(c, *gorunum139.baslik(1), 'Terminal 1', arka=gorunum139.ODAK)
        tus_vur(c, 't', 'alt')
        uygulama_hucre(c, *gorunum139.baslik(), 'Terminal 1', arka=gorunum139.ODAK)
        tus_vur(c, 'y', 'ctrl', 'alt')
        uygulama_hucre(c, *gorunum139.baslik(2), 'Terminal 2', arka=gorunum139.ODAK)
        kapat(c, konum)
        c.shutdown()
    assert ayar_dosyasi(Fat(veri.read()), 'kisayol') == bytes((1, 21, 6, 32, 4, 30, 4))

    with boot(w, nvme, nvme, sata, **acilis) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        konum = len(c.output())
        c.input(KOMUT)
        uygulama_hucre(c, *gorunum139.baslik(2), 'Terminal 2', arka=gorunum139.ODAK)
        panel(c, 'Terminal  Ctrl+Alt+Y')
        tus_vur(c, 'backspace')
        uygulama_hucre(c, 32, 48, 'Terminal  Alt+T', arka=gorunum139.PNC_ODAK)
        tus_vur(c, 'esc')
        tus_vur(c, 't', 'alt')
        uygulama_hucre(c, *gorunum139.baslik(3), 'Terminal 3', arka=gorunum139.ODAK)
        kapat(c, konum)
        c.shutdown()
    assert ayar_dosyasi(Fat(veri.read()), 'kisayol') == bytes((1, 20, 4, 32, 4, 30, 4))
    print('DALGA43 KISAYOL OK atama, çakışma, ayrılmış tuş, eski tuş ve kalıcı varsayılan')


def kilit_kos(w, nvme, sata, veri, elf, ornek):
    from hashlib import sha256
    from dalga31_kullanici_kahin import parola_komut

    fikstur = {'ayarlar': {'sistem.cfg': b'ekran=1280x800\n'},
               '': {'masaustu.elf': elf.read_bytes()}}
    veri_yukle(w, veri, fikstur)
    acilis = {**ACILIS, 'ag_aygitlari': ('-nic', 'none')}
    with boot(w, nvme, nvme, sata, **acilis) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        konum = baslat(c)
        tus_vur(c, 'l', 'ctrl', 'alt')
        uygulama_hucre(c, 1032, 744, 'Kilit için parola gerekli', arka=gorunum139.ALT)
        uygulama_hucre(c, *gorunum139.hucre(), '> ')
        kapat(c, konum)
        c.shutdown()

    parola = 'deneme43'
    tuz = '0123456789abcdef0123456789abcdef'
    ozet = sha256((tuz+parola).encode()).hexdigest()
    fikstur['sistem'] = {'kullanicilar': f'yonetici:0:0:/ev:{tuz}:{ozet}\n'.encode()}
    veri_yukle(w, veri, fikstur)
    with boot(w, nvme, nvme, sata, **acilis) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        parola_komut(c, 'giris yonetici', parola, b'GIRIS yonetici\n')
        konum = baslat(c)
        c.input('echo masa-kaydi')
        uygulama_hucre(c, *gorunum139.hucre(satir=1), 'masa-kaydi')
        kilit_kontrol(lambda *a: tus_vur(c, *a), lambda *a, **k: uygulama_hucre(c, *a, **k), ornek)
        tikla(c, 64, 785)
        # İlk iki panel satırından sonra terminal çıktısı duvarla örtülmeli.
        uygulama_hucre(c, 32, 96, 'F2 Kullanıcı değiştir', arka=gorunum139.PASIF)
        uygulama_hucre(c, *gorunum139.panel(7), 'TR-Q  Büyük harf kapalı', arka=gorunum139.PASIF)
        uygulama_hucre(c, *gorunum139.panel(8), 'Parolanı unuttuysan yöneticine başvur', arka=gorunum139.PASIF)
        uygulama_hucre(c, *gorunum139.hucre(satir=1), ' '*10, arka=gorunum139.DUVAR)
        for _ in range(5):
            c.input('yanlis43')
            uygulama_hucre(c, 32, 80, 'Parola yanlış', arka=gorunum139.PASIF)
        c.input(parola)
        uygulama_hucre(c, 32, 80, 'Çok fazla deneme, bekleyin', arka=gorunum139.PASIF)
        ilk = c.tik()
        son = tik_bekle(c.tik, 3100, ilk=ilk, sure=60, surec=p, aralik=.4, ad='Kilit bekleme süresi')
        print('Kilit bekleme süresi', son-ilk, 'konuk tiki', flush=True)
        c.input(parola)
        uygulama_hucre(c, *gorunum139.hucre(satir=1), 'masa-kaydi')
        c.input('echo acildi')
        uygulama_hucre(c, *gorunum139.hucre(satir=3), 'acildi')
        assert parola.encode() not in c.output() and b'yanlis43' not in c.output()
        kapat(c, konum)
        c.shutdown()
    print('DALGA43 KİLİT OK kayıt önkoşulu, maskeli giriş, yanlış parola, bekleme ve oturum dönüşü')


def klavye_kos(w, nvme, sata, veri, elf, ornek):
    veri_yukle(w, veri, {'ayarlar': {'sistem.cfg': b'ekran=1280x800\n'},
                        '': {'masaustu.elf': elf.read_bytes()}})

    def cubuk(c, metin):
        uygulama_hucre(c, 1280-168, gorunum139.cubuk(), metin, on=gorunum139.IPUCU, arka=gorunum139.ALT)

    with boot(w, nvme, nvme, sata, **ACILIS) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        konum = baslat(c)
        cubuk(c, 'TR-Q')
        ayarlar_ac(c)
        uygulama_hucre(c, *gorunum139.ayar(2, 3, deger=True), 'Türkçe Q', arka=gorunum139.IC)
        tikla(c, *gorunum139.ayar(2, 3))
        cubuk(c, 'US')
        c.vurus('spc', 'ctrl', 'alt')
        cubuk(c, 'TR-F')
        uygulama_hucre(c, *gorunum139.ayar(2, 3, deger=True), 'Türkçe F', arka=gorunum139.SECIM, on=gorunum139.BEYAZ)
        screendump(c.q.f, ornek, c.q.response)
        kapat(c, konum)
    assert b'klavye=tr-f\n' in ayar_dosyasi(Fat(veri.read()), 'sistem.cfg')
    with boot(w, nvme, nvme, sata, **ACILIS) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        adres = c.sayi('EKRAN_AYNA_TABAN')
        # F düzeninde "tusum iı" yazıp diskten geri yüklenen düzeni ölç.
        for ad in ('h', 'a', 'm', 'a', 'k', 'spc', 's', 'r', 'ret'):
            c.vurus(ad)
        satir = '> tusum iı\n'.encode()
        bekle('Yeniden açılışta Türkçe F', lambda: c.mem(adres, len(satir)), lambda x: x == satir, surec=p)
    print('DALGA45 KLAVYE OK ayar, kısayol, piksel ve yeniden açılış')


def tekrar_kos(w, nvme, sata, veri, elf, ornek):
    veri_yukle(w, veri, {'ayarlar': {'sistem.cfg': b'ekran=1280x800\ntekrar_gecikme=200\n'},
                        '': {'masaustu.elf': elf.read_bytes()}})
    caps = (1098, 788)
    num = (1105, 788)
    arka = gorunum139.ALT
    with boot(w, nvme, nvme, sata, klavye_izi=True, **ACILIS) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        baslat(c)
        ayarlar_ac(c)
        uygulama_hucre(c, *gorunum139.ayar(2, 11, deger=True), '200 ms  F7')
        c.vurus('f7')
        uygulama_hucre(c, *gorunum139.ayar(2, 11, deger=True), '350 ms  F7')
        c.vurus('f8')
        uygulama_hucre(c, *gorunum139.ayar(2, 12, deger=True), '25 Hz  F8')
        piksel_kontrol(c, [(*caps, arka), (*num, arka)])
        c.vurus('caps_lock')
        piksel_kontrol(c, [(*caps, gorunum139.BASARI), (*num, arka)])
        c.vurus('num_lock')
        piksel_kontrol(c, [(*caps, gorunum139.BASARI), (*num, 0xf2b45d)])
        screendump(c.q.f, ornek, c.q.response)
        c.vurus('caps_lock')
        c.vurus('num_lock')
        piksel_kontrol(c, [(*caps, arka), (*num, arka)])
        iz = (w / 'dalga12-qemu.log').read_bytes()
        assert list(map(int, re.findall(rb' ledstate (\d+)', iz)))[-4:] == [4, 6, 2, 0]
        kapat(c, len(c.output()))
        assert c.sayi('kt_ilk_bekleme') == 35 and c.sayi('kt_aralik') == 4
        for sure in (17, 63, 91):
            tekrar(c, sure, gecikme=35, aralik=4)
    kayit = ayar_dosyasi(Fat(veri.read()), 'sistem.cfg')
    assert b'tekrar_gecikme=350\n' in kayit and b'tekrar_hizi=25\n' in kayit
    print('DALGA45 TEKRAR OK gecikme, hız, LED ve ekran göstergesi')


def kirli_belgeyle_cik(c, konum, dx=0):
    c.vurus('esc', 'ctrl', 'shift')
    x, y = gorunum139.kutu(1280, 800)
    uygulama_hucre(c, x+dx, y, 'Kaydetmeden kapat? E/H',
                   arka=gorunum139.BOLME, on=gorunum139.BEYAZ)
    c.vurus('e')
    c.vurus('esc', 'ctrl', 'shift')
    kapat(c, konum, esc=False)


def secim_kos(w, nvme, sata, veri, elf, ornek):
    veri_yukle(w, veri, {'ayarlar': {'sistem.cfg': b'ekran=1280x800\n',
                                    'menu': b'duzenle\ntarayici\nterminal\nkapat\n'},
                        '': {'masaustu.elf': elf.read_bytes()}})

    def tiklar(c, x, y, adet):
        git(c, x, y)
        for _ in range(adet):
            dugme_bekle(c, True)
            dugme_bekle(c, False)
        git(c, 1180, 640)

    def metin_sec(c, x, y, on, arka, *, girdi=False):
        yaz(c, 'bir iki son')
        uygulama_hucre(c, x, y, 'bir iki son', arka=arka, girdi=girdi)
        c.vurus('left', 'shift')
        uygulama_hucre(c, x + 80, y, 'n', on=arka if on == gorunum139.ON else gorunum139.ON, arka=on, girdi=girdi)
        c.vurus('left', 'ctrl', 'shift')
        uygulama_hucre(c, x + 64, y, 'son', on=arka if on == gorunum139.ON else gorunum139.ON, arka=on, girdi=girdi)
        tiklar(c, x + 33, y + 3, 2)
        uygulama_hucre(c, x + 32, y, 'iki', on=arka if on == gorunum139.ON else gorunum139.ON, arka=on, girdi=girdi)
        tiklar(c, x + 49, y + 3, 3)
        uygulama_hucre(c, x, y, 'bir iki son', on=arka if on == gorunum139.ON else gorunum139.ON, arka=on, girdi=girdi)

    with boot(w, nvme, nvme, sata, **ACILIS) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        konum = baslat(c)
        metin_sec(c, *gorunum139.hucre(sutun=2), gorunum139.ON, gorunum139.IC, girdi=True)
        c.vurus('backspace')
        uygulama_hucre(c, *gorunum139.hucre(sutun=3), '   ', girdi=True)
        c.vurus('f1', 'alt')
        c.vurus('ret')
        uygulama_hucre(c, *gorunum139.baslik(2), 'Düzenle', arka=gorunum139.ODAK)
        metin_sec(c, *gorunum139.belge(2), gorunum139.ODAK, gorunum139.IC)
        screendump(c.q.f, ornek, c.q.response)
        c.vurus('backspace')
        uygulama_hucre(c, *gorunum139.belge(2, 1), '   ')
        c.vurus('f1', 'alt')
        c.vurus('down')
        c.vurus('ret')
        uygulama_hucre(c, *gorunum139.yalin(3, baslik=True), 'Metin tarayıcı', arka=gorunum139.PNC_ODAK)
        c.vurus('l', 'ctrl')
        metin_sec(c, *gorunum139.yalin(3, satir=1), gorunum139.ON, gorunum139.PANEL)
        c.vurus('backspace')
        uygulama_hucre(c, *gorunum139.yalin(3, satir=1), '   ', arka=gorunum139.PANEL)
        kirli_belgeyle_cik(c, konum)
    print('DALGA45 SEÇİM OK terminal, düzenleyici ve adres çubuğu')


def yazi_kos(w, nvme, sata, veri, elf, ornek):
    veri_yukle(w, veri, {'ayarlar': {'sistem.cfg': b'ekran=1280x800\n', 'erisim': b'20\n'},
                        '': {'masaustu.elf': elf.read_bytes()}})
    metin = 'çğıiöşüÇĞIİÖŞÜ'
    # Girdi çizgisi 2× yazıda da yalnız bir fiziksel satır kaplar.
    gen = len(metin)*16
    hedef = gorunum139.CIZGI.to_bytes(3, 'big')*gen + gri_metin(metin)[3*gen:]
    assert len(set(zip(hedef[::3], hedef[1::3], hedef[2::3]))) > 2

    def gri_olc(c, x, y, metin, rgb, ad):
        gen = 16 * len(metin)
        def piksel(i, j):
            p = 3 * (j * gen + i)
            return rgb[p:p + 3]
        return piksel_alani(c, x, y, gen, 32, piksel, ad)

    def yaz_ve_olc(c, *, gri):
        kodlar = ('dot', 'bracket_left', 'i', 'apostrophe', 'comma', 'semicolon', 'bracket_right')
        for mod in ((), ('shift',)):
            for kod in kodlar:
                c.vurus(kod, *mod)
        if gri:
            gri_olc(c, *gorunum139.hucre(sutun=4), metin, hedef, 'Türkçe gri glifler')
        else:
            uygulama_hucre(c, *gorunum139.hucre(sutun=4), metin, olcek=2, girdi=True)

    with boot(w, nvme, nvme, sata, **ACILIS) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        konum = baslat(c, olcek=2)
        yaz_ve_olc(c, gri=False)
        ayarlar_ac(c)
        renkler = dict(on=gorunum139.BEYAZ, arka=gorunum139.SECIM)
        uygulama_hucre(c, *gorunum139.ayar(2, 0, 2, deger=True), '2x  F2', olcek=2, **renkler)
        c.vurus('f9')
        gri_olc(c, *gorunum139.ayar(2, 0, 2, True), '2x gri  F9', gri_metin('2x gri  F9', **renkler), 'Ayarlar gri glifi')
        tikla(c, 104, 790)
        gri_olc(c, *gorunum139.hucre(sutun=4), metin, hedef, 'Türkçe gri glifler')
        screendump(c.q.f, ornek, c.q.response)
        c.vurus('esc', 'ctrl', 'shift')
        kapat(c, konum, esc=False)
    assert ayar_dosyasi(Fat(veri.read()), 'erisim') == b'28\n'
    with boot(w, nvme, nvme, sata, **ACILIS) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        c.input(KOMUT)
        gri_olc(c, *gorunum139.hucre(), '> ', gri_metin('> '), 'Yeniden açılışta gri yazı')
        yaz_ve_olc(c, gri=True)
    print('DALGA45 YAZI OK 14 Türkçe karakter, 2× PSF ve gri yol, yeniden açılış')


def duzenle_kos(w, nvme, sata, veri, elf, ornek):
    veri_yukle(w, veri, {'ayarlar': {'sistem.cfg': b'ekran=1280x800\n',
                                    'menu': b'duzenle\nterminal\nkapat\n'},
                        '': {'masaustu.elf': elf.read_bytes()}})
    x, y = gorunum139.hucre(2)
    bx, _ = gorunum139.belge(2)

    def durum(c, metin):
        return uygulama_hucre(c, *gorunum139.durum(), metin, arka=gorunum139.ALT)

    def turkce(c, buyuk):
        for kod in ('dot', 'bracket_left', 'i', 'apostrophe', 'comma', 'semicolon', 'bracket_right'):
            c.vurus(kod, *('shift',) if buyuk else ())

    def sorgu(c, tus, metin):
        c.vurus(tus, 'ctrl')
        yaz(c, metin)
        c.vurus('ret')

    with boot(w, nvme, nvme, sata, **ACILIS) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        konum = baslat(c)
        c.vurus('f1', 'alt')
        c.vurus('ret')
        uygulama_hucre(c, *gorunum139.baslik(2), 'Düzenle', arka=gorunum139.ODAK)
        turkce(c, True)
        c.vurus('ret')
        turkce(c, False)
        c.vurus('ret')
        yaz(c, 'son')
        # Numaralar açılışta görünür. Kısayol kapatıp yeniden açmalı.
        c.vurus('l', 'ctrl')
        uygulama_hucre(c, x, y, 'ÇĞIİÖŞÜ')
        c.vurus('l', 'ctrl')
        uygulama_hucre(c, x, y, '1', on=gorunum139.IPUCU, arka=gorunum139.ALT)
        uygulama_hucre(c, x, y + 32, '3', on=gorunum139.IPUCU, arka=gorunum139.ALT)
        sorgu(c, 'g', '1')
        c.vurus('f', 'ctrl')
        turkce(c, False)
        c.vurus('ret')
        durum(c, 'Bulundu')
        _, ekran = uygulama_hucre(c, bx, y, 'ÇĞIİÖŞÜ', arka=gorunum139.ODAK)
        ornek.write_bytes(ekran.read_bytes())
        c.vurus('apostrophe', 'ctrl')
        durum(c, 'Harfe duyarlı')
        sorgu(c, 'g', '1')
        c.vurus('f', 'ctrl')
        turkce(c, False)
        c.vurus('ret')
        uygulama_hucre(c, bx, y + 16, 'çğıiöşü', arka=gorunum139.ODAK)
        sorgu(c, 'g', '999')
        durum(c, 'Satır bulunamadı')
        sorgu(c, 'f', 'yok')
        durum(c, 'Bulunamadı')
        c.vurus('apostrophe', 'ctrl')
        c.vurus('h', 'ctrl')
        turkce(c, False)
        c.vurus('ret')
        yaz(c, 'yeni\n2\n')
        durum(c, 'Değiştirilen 2')
        uygulama_hucre(c, bx, y, 'yeni')
        uygulama_hucre(c, bx, y + 16, 'yeni')
        c.vurus('z', 'ctrl')
        uygulama_hucre(c, bx, y, 'ÇĞIİÖŞÜ')
        c.vurus('y', 'ctrl')
        uygulama_hucre(c, bx, y, 'yeni')
        c.vurus('esc', 'ctrl', 'shift')
        uygulama_hucre(c, *gorunum139.kutu(1280, 800), 'Kaydetmeden kapat? E/H',
                       arka=gorunum139.BOLME, on=gorunum139.BEYAZ)
        c.vurus('e')
        kapat(c, konum)
    print('DALGA48 DÜZENLE satır numarası, Türkçe arama, tümünü değiştir ve geçmiş', flush=True)


def duzenle_kapanis_kos(w, nvme, sata, veri, elf, ornek):
    veri_yukle(w, veri, {'ayarlar': {'sistem.cfg': b'ekran=1280x800\n',
                                    'menu': b'duzenle\nterminal\nkapat\n'},
                        '': {'masaustu.elf': elf.read_bytes()}})

    def duzenle(c):
        c.vurus('f1', 'alt')
        c.vurus('ret')
        uygulama_hucre(c, *gorunum139.baslik(2), 'Düzenle', arka=gorunum139.ODAK)

    def durum(c, metin):
        uygulama_hucre(c, *gorunum139.durum(), metin, arka=gorunum139.ALT)

    with boot(w, nvme, nvme, sata, kapaninca_dur=True, **ACILIS) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        baslat(c)
        duzenle(c)
        yaz(c, 'ilk')
        c.vurus('s', 'ctrl')
        yaz(c, 'not.txt\n')
        durum(c, 'Kaydedildi')
        yaz(c, 'x')
        c.vurus('f4', 'alt')
        uygulama_hucre(c, *gorunum139.kutu(1280, 800), 'Kaydetmeden kapat? E/H',
                       arka=gorunum139.BOLME, on=gorunum139.BEYAZ)
        c.vurus('h')
        uygulama_hucre(c, *gorunum139.belge(2), 'ilkx')
        tikla(c, *gorunum139.kapat(2))
        uygulama_hucre(c, *gorunum139.kutu(1280, 800), 'Kaydetmeden kapat? E/H',
                       arka=gorunum139.BOLME, on=gorunum139.BEYAZ)
        c.vurus('e')
        uygulama_hucre(c, *gorunum139.hucre(), '> ')

        duzenle(c)
        yaz(c, 'kayitsiz')
        uygulama_hucre(c, *gorunum139.belge(2), 'kayitsiz')
        q.call('system_powerdown')
        _, ekran = uygulama_hucre(c, 1032, 744, 'Belge kaydedilmedi. E/H', arka=gorunum139.ALT)
        ornek.write_bytes(ekran.read_bytes())
        c.vurus('h')
        wait_for(p, lambda: c.mem(c.symbols['ks_guc_onay'], 1) == b'\0')
        assert q.call('query-status')['status'] == 'running'
        uygulama_hucre(c, *gorunum139.belge(2), 'kayitsiz')
        q.call('system_powerdown')
        uygulama_hucre(c, 1032, 744, 'Belge kaydedilmedi. E/H', arka=gorunum139.ALT)
        q.call('send-key', {'keys': [{'type': 'qcode', 'data': 'e'}]})
        wait_for(p, lambda: q.call('query-status')['status'] == 'shutdown')
        assert 'Sistem kapat'.encode() in ser.read_bytes()
        q.call('quit')
        assert p.wait(timeout=5) == 0
    assert Fat(veri.read()).get('/not.txt') == b'ilk'
    print('DALGA48 KAPANIŞ pencere ve güç düğmesi onayı, iptal ve disk doğrulandı', flush=True)


def arayuz_kos(w, nvme, sata, veri, elf, ornek):
    veri_yukle(w, veri, {'ayarlar': {'sistem.cfg': b'ekran=1280x800\n',
                                    'menu': b'ayarlar\nterminal\nkapat\n'},
                        '': {'masaustu.elf': elf.read_bytes()}})
    font = font_yukle()

    def alan(c, oran, boyut, x, y, gen, yuk, model, ad):
        def sinir(koordinat):
            return (koordinat * oran + 99) // 100
        fx, fy = sinir(x), sinir(y)
        fg, fh = sinir(x + gen) - fx, sinir(y + yuk) - fy
        def piksel(i, j):
            return model((fx + i) * 100 // oran - x, (fy + j) * 100 // oran - y).to_bytes(3, 'big')
        return piksel_alani(c, fx, fy, fg, fh, piksel, ad, boyut=boyut)

    def metin(c, oran, boyut, x, y, s, arka, on=gorunum139.ON):
        gen = len(s) * 8
        glifler = [arka] * (gen * 16)
        for i, harf in enumerate(s):
            glif_ciz(glifler, gen, 16, font, i * 8, 0, ord(harf), on, arka)
        return alan(c, oran, boyut, x, y, gen, 16,
                    lambda i, j: glifler[j * gen + i], f'{oran}% {s}')

    pencere = gorunum139.pencere(1280, 800, 2)

    def cerceve(c, oran, boyut):
        nonlocal pencere
        gen, yuk = ((n-1)*100//oran+1 for n in boyut)
        ust = yuk//16*16-24
        pencere = gorunum139.sigdir(pencere, gen, ust)
        _, x, y, _, _ = pencere
        metin(c, oran, boyut, x+8, y+8, 'Ayarlar', gorunum139.ODAK)
        metin(c, oran, boyut, 8, ust+8, ' KEMGU', gorunum139.SECIM, gorunum139.BEYAZ)
        # Sol kenar kapalıysa simgeyi öndeki pencerenin altında arama.
        if x >= 60:
            alan(c, oran, boyut, 32, 16, 4, 4,
                 lambda i, j: gorunum139.PNC_ODAK if i == 0 or j == 0 else gorunum139.IC, 'Terminal simgesi')
        return ust

    with boot(w, nvme, nvme, sata, **ACILIS) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        konum = baslat(c)
        c.vurus('f1', 'alt')
        c.vurus('ret')
        cerceve(c, 100, (1280, 800))
        c.vurus('f10')
        ust = cerceve(c, 150, (1280, 800))
        # Fare fiziksel pikselden mantıksal göreve dönüştürülür.
        tikla(c, 90, (ust + 16) * 150 // 100)
        menu_y = ust-8-6-3*26+5
        metin(c, 150, (1280, 800), 20, menu_y, 'Ayarlar', gorunum139.SECIM, gorunum139.BEYAZ)
        c.vurus('esc')
        c.vurus('f10')
        cerceve(c, 200, (1280, 800))
        c.vurus('up')
        c.vurus('up')
        c.vurus('ret')
        cerceve(c, 200, (1920, 1080))
        c.vurus('ret')
        screendump(c.q.f, ornek, c.q.response)
        c.vurus('esc', 'ctrl', 'shift')
        kapat(c, konum, esc=False)
    kayit = ayar_dosyasi(Fat(veri.read()), 'sistem.cfg')
    assert b'ekran=1920x1080\n' in kayit and b'arayuz_olcegi=200\n' in kayit
    print('DALGA45 ARAYÜZ OK %100/%150/%200, fare ve 1920x1080 kip geçişi')


def sanal_masa_kos(w, nvme, sata, veri, elf, ornek):
    veri_yukle(w, veri, {'ayarlar': {'sistem.cfg': b'ekran=1280x800\n'},
                         '': {'masaustu.elf': elf.read_bytes()}})
    acilis = {**ACILIS, 'ag_aygitlari': ('-nic', 'none')}

    def gosterge(c, etkin):
        def renk(x, _y):
            if x % 10 >= 7:
                return bytes.fromhex('223249')
            return (gorunum139.BASARI if x // 10 == etkin else gorunum139.GOSTERGE).to_bytes(3, 'big')

        return piksel_alani(c, 1218, 777, 37, 3, renk, f'Masaüstü göstergesi {etkin + 1}')

    def arka(x, y):
        return gorunum139.duvar_rengi(y).to_bytes(3, 'big')

    def bos(c, x, y):
        return piksel_alani(c, x, y, 6, 6, lambda i, j: arka(x + i, y + j), 'Pencere yok')

    with boot(w, nvme, nvme, sata, **acilis) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        konum = baslat(c)
        gosterge(c, 0)
        # Alt+Sağ pencereyi sekiz piksel taşır. Masa değişmeden geri getir.
        tus_vur(c, 'right', 'alt')
        x, y = gorunum139.baslik()
        uygulama_hucre(c, x+8, y, 'Terminal 1', arka=gorunum139.ODAK)
        gosterge(c, 0)
        tus_vur(c, 'left', 'alt')
        uygulama_hucre(c, *gorunum139.baslik(1), 'Terminal 1', arka=gorunum139.ODAK)
        tus_vur(c, 'left', 'ctrl', 'alt')
        gosterge(c, 3)
        bos(c, *gorunum139.baslik())
        tus_vur(c, 'up', 'ctrl', 'alt')
        gosterge(c, 2)
        tus_vur(c, 'down', 'ctrl', 'alt')
        gosterge(c, 3)
        tus_vur(c, 'right', 'ctrl', 'alt')
        gosterge(c, 0)
        tus_vur(c, 'f1', 'alt')
        tus_vur(c, 'down')
        tus_vur(c, 'ret')
        uygulama_hucre(c, *gorunum139.baslik(2), 'Dosyalar', arka=gorunum139.ODAK)
        tus_vur(c, 'right', 'ctrl', 'alt', 'shift')
        gosterge(c, 0)
        uygulama_hucre(c, *gorunum139.baslik(1), 'Terminal 1', arka=gorunum139.ODAK)
        # Gizli pencerenin üst kenarı tıklamayı yakalayamaz.
        tikla(c, *gorunum139.baslik(2))
        uygulama_hucre(c, *gorunum139.baslik(1), 'Terminal 1', arka=gorunum139.ODAK)
        tus_vur(c, 'right', 'ctrl', 'alt')
        gosterge(c, 1)
        _, ekran = uygulama_hucre(c, *gorunum139.baslik(2), 'Dosyalar', arka=gorunum139.ODAK)
        bos(c, *gorunum139.baslik())
        ornek.write_bytes(ekran.read_bytes())
        c.vurus('esc', 'ctrl', 'shift')
        kapat(c, konum, esc=False)
        c.shutdown()

    kayit = ayar_dosyasi(Fat(veri.read()), 'masa.dat')
    assert struct.unpack_from('<8s2Q', kayit) == (b'KEMMAS43', 2, 34)
    assert struct.unpack_from('<Q', kayit, 24 + 5 * 8)[0] == 0
    assert struct.unpack_from('<Q', kayit, 24 + 1080 + 5 * 8)[0] == 2
    assert struct.unpack_from('<Q', kayit, len(kayit) - 8)[0] == zlib.crc32(kayit[:-8])

    with boot(w, nvme, nvme, sata, **acilis) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        konum = len(c.output())
        c.input(KOMUT)
        gosterge(c, 1)
        uygulama_hucre(c, *gorunum139.baslik(2), 'Dosyalar', arka=gorunum139.ODAK)
        bos(c, *gorunum139.baslik())
        tus_vur(c, 'left', 'ctrl', 'alt')
        gosterge(c, 0)
        uygulama_hucre(c, *gorunum139.baslik(1), 'Terminal 1', arka=gorunum139.ODAK)
        c.vurus('esc', 'ctrl', 'shift')
        kapat(c, konum, esc=False)
        c.shutdown()
    print('DALGA45 SANAL MASA OK dört masa, pencere taşıma, odak, görev çubuğu ve yeniden açılış', flush=True)


def doseme_kos(w, nvme, sata, veri, elf, ornek):
    veri_yukle(w, veri, {'ayarlar': {'sistem.cfg': b'ekran=1280x800\n',
                                    'menu': b'ayarlar\nterminal\nkapat\n'},
                         '': {'masaustu.elf': elf.read_bytes()}})
    kenar = gorunum139.KENAR

    def cerceve(c, x, y, gen, yuk):
        return piksel_kontrol(c, ((x, y + 20, kenar), (x + gen - 1, y + 20, kenar),
                                  (x + gen - 8, y + yuk - 1, kenar)))

    with boot(w, nvme, nvme, sata, **ACILIS) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        konum = baslat(c)
        tus_vur(c, 'left')
        _, x, y, en, boy = gorunum139.pencere(1280, 800)
        cerceve(c, x, y, en, boy)
        surukle(c, x+36, y+8, 1, 330)
        cerceve(c, 0, 0, 640, 776)
        surukle(c, 100, 8, 1279, 775)
        cerceve(c, 640, 388, 640, 388)
        surukle(c, 700, 396, 500, 310)
        # Çözmede yatay tutuş oranı korunur, alt kenar çubukta durur.
        cerceve(c, min(500-60*en//640, 1280-en), min(310-8, 776-boy), en, boy)
        tus_vur(c, 'up', 'meta_l')
        cerceve(c, 0, 0, 1280, 388)
        tus_vur(c, 'left', 'meta_l')
        cerceve(c, 0, 0, 640, 388)
        tus_vur(c, 'right', 'meta_l')
        cerceve(c, 640, 0, 640, 388)
        tus_vur(c, 'down', 'meta_l')
        cerceve(c, 640, 388, 640, 388)
        tus_vur(c, 'left', 'meta_l')
        cerceve(c, 0, 388, 640, 388)
        tus_vur(c, 'f1', 'alt')
        tus_vur(c, 'ret')
        uygulama_hucre(c, *gorunum139.baslik(2), 'Ayarlar', arka=gorunum139.ODAK)
        tus_vur(c, 'up')
        tus_vur(c, 'up')
        uygulama_hucre(c, *gorunum139.ayar(2, 7, deger=True), '1280x800',
                       on=gorunum139.BEYAZ, arka=gorunum139.SECIM)
        tus_vur(c, 'ret')
        uygulama_hucre(c, *gorunum139.kutu(1280, 800), 'Yeni ekran kipi kalsın mı?',
                       on=gorunum139.BEYAZ, arka=gorunum139.BOLME)
        tus_vur(c, 'ret')
        nokta = kenar.to_bytes(3, 'big')
        piksel_alani(c, 959, 560, 1, 20, lambda i, j: nokta, '1920×1080 çeyrek sağ kenarı', boyut=(1920, 1080))
        _, goruntu = uygulama_hucre(c, 8, (1080//16*16-24)//2+8, 'Terminal 1', arka=gorunum139.PASIF)
        ornek.write_bytes(goruntu.read_bytes())
        c.vurus('esc', 'ctrl', 'shift')
        kapat(c, konum, esc=False)
        c.shutdown()
    print('DALGA45 DÖŞEME OK kenar, köşe, çözme, Super+Ok ve 1920×1080', flush=True)


def pencere_gecisi_kos(w, nvme, sata, veri, elf, ornek):
    veri_yukle(w, veri, {'ayarlar': {'sistem.cfg': b'ekran=1280x800\n'},
                         '': {'masaustu.elf': elf.read_bytes()}})
    baslik_on, arka = gorunum139.ON, gorunum139.IC
    odak, etkin_degil = gorunum139.PNC_ODAK, gorunum139.PASIF
    font = font_yukle()

    def onizleme(c, x, satir, metin):
        gen = gorunum139.tuval(1280, 800, 1)[2]
        boy = gorunum139.durum(1)[1] - gorunum139.hucre()[1]
        kaynak = [arka] * (gen * 16)
        for i, harf in enumerate(metin):
            glif_ciz(kaynak, gen, 16, font, 8 * i, 0, ord(harf), baslik_on, arka)
        # Ters örnekleme ile yalnız bu satıra düşen küçük resim pikselleri.
        ust = (satir * 16 * 56 + boy - 1) // boy
        son = ((satir+1) * 16 * 56 + boy - 1) // boy

        def piksel(i, j):
            sx = i * gen // 116
            sy = (ust + j) * boy // 56 - satir * 16
            return kaynak[sy * gen + sx].to_bytes(3, 'big')

        return piksel_alani(c, x, 368 + ust, 116, son-ust, piksel, f'{metin} küçük önizlemesi')

    def panel_yok(c):
        return piksel_alani(c, 508, 344, 8, 3, lambda i, j: gorunum139.IC.to_bytes(3, 'big'), 'Geçiş paneli kapalı')

    def ikinci(c):
        tus_vur(c, 'f1', 'alt')
        tus_vur(c, 'ret')
        uygulama_hucre(c, *gorunum139.baslik(2), 'Terminal 2', arka=gorunum139.ODAK)

    with boot(w, nvme, nvme, sata, **ACILIS) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        konum = baslat(c)
        c.input('echo AAAAAAAA')
        bir, _ = uygulama_hucre(c, *gorunum139.hucre(), 'AAAAAAAA', satirlar=5)
        tus_vur(c, 'f1', 'alt')
        tus_vur(c, 'down')
        tus_vur(c, 'ret')
        uygulama_hucre(c, *gorunum139.baslik(2), 'Dosyalar', arka=gorunum139.ODAK)
        tus_vur(c, 'f4', 'alt')
        uygulama_hucre(c, *gorunum139.baslik(1), 'Terminal 1', arka=gorunum139.ODAK)
        tus_vur(c, 'f1', 'alt')
        tus_vur(c, 'up')
        tus_vur(c, 'ret')
        uygulama_hucre(c, *gorunum139.baslik(2), 'Terminal 2', arka=gorunum139.ODAK)
        c.input('echo BBBBBBBB')
        iki, _ = uygulama_hucre(c, *gorunum139.hucre(2), 'BBBBBBBB', satirlar=5)
        tus_vur(c, 'tab')
        panel_yok(c)
        uygulama_hucre(c, *gorunum139.baslik(2), 'Terminal 2', arka=gorunum139.ODAK)
        tus_bekle(c, 'alt', True)
        tus_vur(c, 'tab')
        uygulama_hucre(c, 518, 350, 'Terminal 2', arka=etkin_degil)
        uygulama_hucre(c, 650, 350, 'Terminal 1', arka=odak)
        onizleme(c, 516, (iki - gorunum139.hucre(2)[1]) // 16, 'BBBBBBBB')
        yol = onizleme(c, 648, (bir - gorunum139.hucre()[1]) // 16, 'AAAAAAAA')
        ornek.write_bytes(yol.read_bytes())
        tus_vur(c, 'tab')
        uygulama_hucre(c, 518, 350, 'Terminal 2', arka=odak)
        tus_bekle(c, 'alt', False)
        panel_yok(c)
        tus_bekle(c, 'alt', True)
        tus_vur(c, 'tab')
        tus_vur(c, 'tab')
        tus_vur(c, 'f4')
        panel_yok(c)
        tus_bekle(c, 'alt', False)
        uygulama_hucre(c, *gorunum139.baslik(1), 'Terminal 1', arka=gorunum139.ODAK)
        ikinci(c)
        tus_vur(c, 'd', 'meta_l')
        for x, y in ((65, 192), (345, 208)):
            renk = gorunum139.duvar_rengi(y).to_bytes(3, 'big')
            piksel_alani(c, x, y, 3, 3, lambda i, j: renk, 'Küçültülen pencere masaüstünde görünmez')
        tus_vur(c, 'tab', 'alt')
        uygulama_hucre(c, *gorunum139.baslik(2), 'Terminal 2', arka=gorunum139.ODAK)
        c.vurus('esc', 'ctrl', 'shift')
        kapat(c, konum, esc=False)
        c.shutdown()
    kayit = ayar_dosyasi(Fat(veri.read()), 'masa.dat')
    assert struct.unpack_from('<8s2Q', kayit) == (b'KEMMAS43', 2, 2)
    assert struct.unpack_from('<Q', kayit, 24 + 5 * 8)[0] == 1
    assert struct.unpack_from('<Q', kayit, 24 + 1080 + 5 * 8)[0] == 0
    print('DALGA45 GEÇİŞ OK iki farklı önizleme, Alt+F4, Super+D ve geri açma', flush=True)


def takvim_not_kos(w, nvme, sata, veri, elf, ornek):
    veri_yukle(w, veri, {'ayarlar': {'sistem.cfg': b'ekran=1280x800\n'},
                         '': {'masaustu.elf': elf.read_bytes()}})
    acilis = {**ACILIS, 'ag_aygitlari': ('-nic', 'none')}
    x, y = 912, 524
    ay_adlari = ('Ocak', 'Şubat', 'Mart', 'Nisan', 'Mayıs', 'Haziran',
                 'Temmuz', 'Ağustos', 'Eylül', 'Ekim', 'Kasım', 'Aralık')
    gun_adlari = ('Pazartesi', 'Salı', 'Çarşamba', 'Perşembe', 'Cuma', 'Cumartesi', 'Pazar')
    haftalar = Calendar().monthdayscalendar(RTC.year, RTC.month)
    secilen = RTC.day + 1

    def satir(c, s, metin, **renk):
        return uygulama_hucre(c, x, y + s * 16, metin, **renk)

    def gun_alani(gun):
        return next((x + sutun * 32, y + (2 + hafta) * 16)
                    for hafta, gunler in enumerate(haftalar) for sutun, g in enumerate(gunler)
                    if g == gun)

    def ac(c):
        tikla(c, 1220, 785)
        satir(c, 0, f'{RTC.year:04}-{RTC.month:02}')
        satir(c, 1, ' Pzt Sal Çar Per Cum Cmt Paz')

    def sec(c):
        sx, sy = gun_alani(secilen)
        tikla(c, sx + 8, sy + 8)
        uygulama_hucre(c, sx, sy, f' {secilen:02} ', arka=gorunum139.ODAK)
        bx, by = gun_alani(RTC.day)
        uygulama_hucre(c, bx, by, f'[{RTC.day:02}]')
        satir(c, 9, f'Seçim: {RTC.year:04}-{RTC.month:02}-{secilen:02}')

    with boot(w, nvme, nvme, sata, **acilis) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        konum = baslat(c)
        ac(c)
        satir(c, 8, f'{ay_adlari[RTC.month - 1]}  {gun_adlari[RTC.weekday()]}')
        bx, by = gun_alani(RTC.day)
        uygulama_hucre(c, bx, by, f'[{RTC.day:02}]', arka=gorunum139.ODAK)
        tus_vur(c, 'pgdn')
        satir(c, 0, f'{RTC.year:04}-{RTC.month + 1:02}')
        tus_vur(c, 'pgup')
        satir(c, 0, f'{RTC.year:04}-{RTC.month:02}')
        tus_vur(c, 'ret')
        yaz(c, 'iptal')
        tus_vur(c, 'esc')
        satir(c, 10, 'Son not: (boş)')
        satir(c, 12, 'Not iptal edildi')
        sec(c)
        for not_metni in ('İş planı', 'ikinci not'):
            tus_vur(c, 'ret')
            yaz(c, not_metni)
            satir(c, 10, 'Yeni not: ' + not_metni)
            tus_vur(c, 'ret')
            satir(c, 10, 'Son not: ' + not_metni)
            _, goruntu = satir(c, 12, 'Not kaydedildi')
        ornek.write_bytes(goruntu.read_bytes())
        c.vurus('esc', 'ctrl', 'shift')
        kapat(c, konum, esc=False)
        c.shutdown()

    fat = Fat(veri.read())
    dizin = next(a for a in fat.directory(fat.root) if a.casefold() == 'takvim')
    tarih = f'{RTC.year:04}-{RTC.month:02}-{secilen:02}.txt'
    dosyalar = {a.casefold(): a for a in fat.get('/' + dizin) if a not in ('.', '..')}
    assert set(dosyalar) == {tarih}, dosyalar
    assert fat.get(f'/{dizin}/{dosyalar[tarih]}') == 'İş planı\nikinci not\n'.encode()

    with boot(w, nvme, nvme, sata, **acilis) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        konum = len(c.output())
        c.input(KOMUT)
        satir(c, 0, f'{RTC.year:04}-{RTC.month:02}')
        sec(c)
        satir(c, 10, 'Son not: ikinci not')
        c.vurus('esc', 'ctrl', 'shift')
        kapat(c, konum, esc=False)
        c.shutdown()
    print('DALGA45 TAKVİM OK RTC, Türkçe adlar, seçim, iptal, UTF-8 notlar ve yeniden açılış', flush=True)


def alarm_pcm_denetle(kayit, aygit):
    with wave.open(str(kayit), 'rb') as dosya:
        assert (dosya.getframerate(), dosya.getsampwidth(), dosya.getnchannels()) == (48000, 2, 2)
        ornekler = list(struct.iter_unpack('<hh', dosya.readframes(dosya.getnframes())))
    # 45 ms × 48 kHz, 800 Hz bir 60 karelik dönem. Tonlar arasındaki
    # sessiz süre, konuk zamanlayıcısı ve konak WAV kuyruğuna göre değişebilir.
    beklenen = [round(7000 * math.sin(math.tau * i / 60)) for i in range(45 * 48)]
    konum = 0
    for alarm in (1, 2):
        ilk = next((i for i in range(konum, len(ornekler))
                    if max(map(abs, ornekler[i])) > 16), None)
        assert ilk is not None, (aygit, alarm, 'PCM tonu yok', len(ornekler))
        bas = ilk - 1  # İlk ton örneği sıfır geçişidir.
        son = bas + len(beklenen)
        assert bas >= konum and son <= len(ornekler), (aygit, alarm, bas, son, len(ornekler))
        veri = ornekler[bas:son]
        assert all(sol == sag for sol, sag in veri), (aygit, alarm, 'stereo')
        rms = math.sqrt(sum((sol - genlik) ** 2 for (sol, _), genlik in zip(veri, beklenen)) / len(beklenen))
        assert rms < 170, (aygit, alarm, 'PCM farkı', rms)
        konum = son
    assert all(max(abs(sol), abs(sag)) <= 16 for sol, sag in ornekler[konum:]), (aygit, 'fazladan PCM')
    print('Alarm PCM', aygit, 'iki tam ton', 2 * len(beklenen), 'toplam WAV', len(ornekler), flush=True)


def saat_alarm_kos(w, nvme, sata, veri, elf, ornek):
    veri_yukle(w, veri, {'ayarlar': {'sistem.cfg': b'ekran=1280x800\n'},
                         '': {'masaustu.elf': elf.read_bytes()}})
    x, y = 824, 556

    def satir(c, no, metin, *, sure=15):
        return uygulama_hucre(c, x, y + no * 16, metin, sure=sure)

    def gir(c, tus, deger):
        tus_vur(c, tus)
        yaz(c, deger)
        tus_vur(c, 'ret')

    for aygit in ('hda', 'ac97'):
        kayit = w / f'45-saat-{aygit}.wav'
        ses = ('-nic', 'none', '-audiodev',
               f'wav,id=ses,path={kayit},out.frequency=48000,out.channels=2,out.format=s16')
        if aygit == 'hda':
            # Bu kısa WAV kaydında HDA veri aktarımını, örnekleri yazan
            # ses arka ucunun geri çağrısı ilerletir.
            ses += ('-device', 'ich9-intel-hda,msi=on', '-device', 'hda-output,audiodev=ses,use-timer=off')
        else:
            ses += ('-device', 'AC97,audiodev=ses')
        acilis = {**ACILIS, 'ag_aygitlari': ses, 'rtc_baslangic': RTC.replace(second=32)}
        with boot(w, nvme, nvme, sata, **acilis) as (q, p, ser):
            c = acilis_konsolu(w, q, p, ser)
            konum = baslat(c)
            git(c, 1230, 790)
            fare_olayi(c, 'btn', button='right', down=True)
            fare_olayi(c, 'btn', button='right', down=False)
            uygulama_hucre(c, 824, 532, 'Saat', arka=gorunum139.PNC_ODAK)
            satir(c, 0, '09:42:')
            # Kadranın dış halkası ve 09:42 saat ibresinin bağımsız hesaplanan ucu.
            aci = math.tau * (9 * 5 + 42 // 12) / 60
            hx = 1204 + int(26 * math.sin(aci))
            hy = 608 - int(26 * math.cos(aci))
            piksel_kontrol(c, ((1256, 608, gorunum139.KENAR), (hx, hy, gorunum139.ON)))
            gir(c, 'f7', '25:00')
            satir(c, 11, 'Alarm saati geçersiz')
            gir(c, 'f7', '09:43')
            satir(c, 8, 'Alarm  09:43')
            tus_vur(c, 'f2')
            satir(c, 2, 'Kronometre  00:00:01')
            tus_vur(c, 'f2')
            satir(c, 2, 'Kronometre  00:00:01')
            tus_vur(c, 'f3')
            satir(c, 2, 'Kronometre  00:00:00')
            gir(c, 'f4', '00:02')
            satir(c, 5, 'Geri sayım  00:02')
            tus_vur(c, 'f5')
            satir(c, 11, 'Geri sayım bitti')
            satir(c, 11, 'Alarm zamanı', sure=45)
            _, ekran = satir(c, 8, 'Alarm  kapalı')
            ornek.write_bytes(ekran.read_bytes())
            c.vurus('esc', 'ctrl', 'shift')
            kapat(c, konum, esc=False)
            c.shutdown()
        alarm_pcm_denetle(kayit, aygit)
        print(f'DALGA45 SAAT {aygit}: RTC, kadran, kronometre, geri sayım ve iki PCM alarmı', flush=True)


def muzik_kos(w, nvme, sata, veri, elf, ornek):
    parcalar = (('a.wav', 4, 500, 600), ('b.wav', 1, 750, 850), ('c.wav', 1, 1000, 1100))

    def wav(sn, sol, sag):
        p = BytesIO()
        with wave.open(p, 'wb') as dosya:
            dosya.setparams((2, 2, 48000, 0, 'NONE', 'not compressed'))
            dosya.writeframes(b''.join(struct.pack('<hh',
                round(5000 * math.sin(math.tau * sol * i / 48000)),
                round(6000 * math.sin(math.tau * sag * i / 48000))) for i in range(sn * 48000)))
        return p.getvalue()

    dosyalar = {'ayarlar': {'sistem.cfg': b'ekran=1280x800\nklavye=us\n'},
                '': {'masaustu.elf': elf.read_bytes()},
                'album': {ad: wav(sn, x, y) for ad, sn, x, y in parcalar}}

    def satir(c, no, metin, **renk):
        return uygulama_hucre(c, *gorunum139.yalin(2, satir=no), metin, **renk)

    def ses_kontrol(kayit, aygit):
        with wave.open(str(kayit), 'rb') as dosya:
            veri = list(struct.iter_unpack('<hh', dosya.readframes(dosya.getnframes())))
        boy = 960
        dalgalar = {
            hz: [(math.sin(math.tau * hz * n / 48000), math.cos(math.tau * hz * n / 48000))
                 for n in range(boy)]
            for _, _, sol, sag in parcalar for hz in (sol, sag)
        }

        def genlik(veri, hz, kanal):
            s = sum(ornek[kanal] * sin for ornek, (sin, cos) in zip(veri, dalgalar[hz]))
            c = sum(ornek[kanal] * cos for ornek, (sin, cos) in zip(veri, dalgalar[hz]))
            return math.hypot(s, c) * 2 / boy

        kesitler = [[] for _ in parcalar]
        for bas in range(0, len(veri) - boy, boy):
            kesit = veri[bas:bas+boy]
            for i, (_, _, sol, sag) in enumerate(parcalar):
                x, y = genlik(kesit, sol, 0), genlik(kesit, sag, 1)
                if x > 1900 and y > 2250 and abs((y / x) - 1.2) < 0.1:
                    kesitler[i].append((bas, x))
        assert all(kesitler), [len(k) for k in kesitler]
        assert len(kesitler[1]) >= 40 and len(kesitler[2]) >= 40, [len(k) for k in kesitler]
        # AC97 akışları art arda yazar. Bir ölçüm bloğu iki parçanın sınırını içerebilir.
        for onceki, sonraki in zip(kesitler, kesitler[1:]):
            assert onceki[0][0] < sonraki[0][0] and onceki[-1][0] <= sonraki[0][0], kesitler
        for parca in kesitler[1:]:
            if aygit == 'hda':
                assert abs(parca[len(parca)//2][1] - 4500) <= 40, parca
            else:
                assert parca[len(parca)//2][1] < 4900, parca

    for aygit in ('hda', 'ac97'):
        veri_yukle(w, veri, dosyalar)
        kayit = w / f'45-muzik-{aygit}.wav'
        ses = ('-nic', 'none', '-audiodev',
               f'wav,id=ses,path={kayit},out.frequency=48000,out.channels=2,out.format=s16')
        if aygit == 'hda':
            ses += ('-device', 'ich9-intel-hda,msi=on', '-device', 'hda-output,audiodev=ses')
        else:
            ses += ('-device', 'AC97,audiodev=ses')
        with boot(w, nvme, nvme, sata, **{**ACILIS, 'ag_aygitlari': ses}) as (q, p, ser):
            c = acilis_konsolu(w, q, p, ser)
            konum = baslat(c, us=True)
            tus_vur(c, 'm', 'ctrl', 'alt')
            uygulama_hucre(c, *gorunum139.yalin(2, baslik=True), 'Müzik', arka=gorunum139.PNC_ODAK)
            satir(c, 13, 'Klasörde WAV yok')
            tus_vur(c, 'l', 'ctrl')
            for kod in ('slash', 'e', 'v', 'slash', 'a', 'l', 'b', 'u', 'm'):
                tus_vur(c, kod)
            tus_vur(c, 'ret')
            satir(c, 2, 'a.wav', arka=gorunum139.ODAK)
            satir(c, 3, 'b.wav')
            satir(c, 4, 'c.wav')
            tus_vur(c, 'ret')
            satir(c, 1, 'Oynatılıyor  Ses %100')
            tus_vur(c, 'spc')
            satir(c, 1, 'Duraklatıldı  Ses %100')
            tus_vur(c, 'minus')
            satir(c, 1, 'Duraklatıldı  Ses %90')
            tus_vur(c, 'spc')
            satir(c, 1, 'Oynatılıyor  Ses %90')
            tus_vur(c, 'tab', 'alt')
            c.input('echo calm')
            uygulama_hucre(c, *gorunum139.hucre(), 'calm', satirlar=5, sure=2)
            tus_vur(c, 'tab', 'alt')
            satir(c, 1, 'Oynatılıyor  Ses %90')
            tus_vur(c, 'n')
            _, ekran = satir(c, 3, '> b.wav', arka=gorunum139.ODAK)
            ornek.write_bytes(ekran.read_bytes())
            satir(c, 4, '> c.wav', arka=gorunum139.ODAK)
            satir(c, 13, 'Liste bitti')
            tus_vur(c, 'right', 'ctrl', 'alt')
            tus_vur(c, 'm', 'ctrl', 'alt')
            uygulama_hucre(c, *gorunum139.yalin(2, baslik=True), 'Müzik', arka=gorunum139.PNC_ODAK)
            c.vurus('esc', 'ctrl', 'shift')
            kapat(c, konum, esc=False)
            c.shutdown()
        ses_kontrol(kayit, aygit)
        print(f'DALGA45 MÜZİK {aygit}: üç WAV, duraklatma, ses, sonraki parça ve akıcı terminal', flush=True)


def goruntu_alma_kos(w, nvme, sata, veri, elf, ornek):
    from PIL import Image
    from dalga42_masaustu_kahin import bildirim_goster
    from program15_kahin import rtc_yolu

    veri_yukle(w, veri, {'ayarlar': {'sistem.cfg': b'ekran=1280x800\n',
                                    'menu': b'galeri\nterminal\nkapat\n'},
                         '': {'masaustu.elf': elf.read_bytes()}})
    kaynak = w / 'qmp-kaynak.ppm'
    sonuc = 'Ekran görüntüsü kaydedildi'

    with boot(w, nvme, nvme, sata, **ACILIS) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        konum = baslat(c)
        c.input('echo ekran')
        uygulama_hucre(c, *gorunum139.hucre(), 'ekran', satirlar=5)
        rtc = rtc_yolu(q)

        def saniye():
            return q.call('qom-get', {'path': rtc, 'property': 'date'})['tm_sec']

        once = saniye()
        sn = bekle('Ekran görüntüsü için RTC saniye sınırı', saniye, lambda s: s != once, sure=3, surec=p)
        # RTC değişince görev çubuğu henüz bir önceki saniyeyi gösterebilir.
        uygulama_hucre(c, 1280-24, 800-16, f'{sn:02d}', arka=gorunum139.ALT, sure=3)
        g, h, tam = screendump(q.f, kaynak, q.response)
        assert (g, h) == (1280, 800)
        tus_vur(c, 'print')
        bildirim_goster(c, sonuc)
        tus_vur(c, 'print', 'alt')
        bildirim_goster(c, sonuc)
        tus_vur(c, 'print', 'shift')
        git(c, 41, 50)
        dugme_bekle(c, True)
        dugme_bekle(c, False)
        tus_vur(c, 'print', 'shift')
        dugme_bekle(c, True)
        git(c, 260, 160)
        piksel_kontrol(c, ((41, 50, gorunum139.BASARI), (42, 50, gorunum139.BASARI), (41, 80, gorunum139.BASARI)))
        dugme_bekle(c, False)
        bildirim_goster(c, sonuc)
        _, _, secimden_sonra = screendump(q.f, kaynak, q.response)
        tus_vur(c, 'f1', 'alt')
        tus_vur(c, 'ret')
        uygulama_hucre(c, *gorunum139.yalin(2, baslik=True), 'Resim galerisi', arka=gorunum139.PNC_ODAK)
        tus_vur(c, 'l', 'ctrl')
        yaz(c, '/ev/Resimler')
        tus_vur(c, 'ret')
        uygulama_hucre(c, *gorunum139.yalin(2, satir=1), 'ekran_001.png')

        def onizleme(x, y):
            if x in (0, 95) or y in (0, 63):
                return bytes.fromhex('73d6f5')
            if y < 2 or y >= 62:
                return bytes.fromhex('101d2d')
            sx = (x * 512 // 96) * 1280 // 512
            sy = ((y - 2) * 320 // 60) * 800 // 320
            i = (sy * g + sx) * 3
            return tam[i:i+3]

        yol = piksel_alani(c, 88, 152, 96, 64, onizleme, 'Tam ekran PNG galeri önizlemesi')
        ornek.write_bytes(yol.read_bytes())
        c.vurus('esc', 'ctrl', 'shift')
        kapat(c, konum, esc=False)
        c.shutdown()

    def kirp(veri, x, y, gen, yuk):
        return b''.join(veri[((y + j) * g + x) * 3:((y + j) * g + x + gen) * 3] for j in range(yuk))

    fat = Fat(veri.read())
    dizin = next(a for a in fat.directory(fat.root) if a.casefold() == 'resimler')
    dosyalar = {a.casefold(): a for a in fat.get('/' + dizin) if a not in ('.', '..')}
    assert set(dosyalar) == {f'ekran_{i:03}.png' for i in range(1, 4)}, dosyalar
    _, x, y, en, boy = gorunum139.pencere(g, h)
    for i, (beklenen, boyut) in enumerate(((tam, (g, h)), (kirp(tam, x, y, en, boy), (en, boy)),
                                          (kirp(secimden_sonra, 41, 50, 220, 111), (220, 111))), 1):
        ad = f'ekran_{i:03}.png'
        with Image.open(BytesIO(fat.get(f'/{dizin}/{dosyalar[ad]}'))) as png:
            assert (png.format, png.mode, png.size) == ('PNG', 'RGB', boyut)
            assert png.tobytes() == beklenen, ad
    print('DALGA45 PNG OK tam ekran, pencere, alan, boş seçim ve galeride açma', flush=True)


def bildirim_paneli_kos(w, nvme, sata, veri, elf, ornek):
    from dalga42_masaustu_kahin import bildirim_goster

    veri_yukle(w, veri, {'ayarlar': {'sistem.cfg': b'ekran=1280x800\n'},
                        '': {'masaustu.elf': elf.read_bytes()}})
    ag_yok, png = 'Ağ yok', 'Ekran görüntüsü kaydedildi'
    bildirimler = [ag_yok, ag_yok, png, ag_yok, ag_yok, ag_yok, png, png]

    def satir(c, n, s):
        return uygulama_hucre(c, 32, (n+2)*16, s, arka=gorunum139.PASIF)

    def gorunum(c, bas):
        for i, ad in enumerate(list(reversed(bildirimler))[bas:bas+6], 1):
            _, ekran = satir(c, i, ad + '  09:42')
        return ekran

    acilis = {**ACILIS, 'ag_aygitlari': ('-nic', 'none'), 'rtc_baslangic': RTC.replace(second=0)}
    with boot(w, nvme, nvme, sata, **acilis) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        konum = baslat(c)
        tus_vur(c, 'f3', 'alt')
        satir(c, 0, 'Bildirim geçmişi')
        satir(c, 1, 'Henüz bildirim yok')
        tus_vur(c, 'esc')
        uygulama_hucre(c, 200, 32, ' ', arka=0x101f31)
        for ad in bildirimler:
            if ad == png:
                tus_vur(c, 'print')
            else:
                tikla(c, 1156, 790)
            bildirim_goster(c, ad)
        tus_vur(c, 'f3', 'alt')
        ornek.write_bytes(gorunum(c, 0).read_bytes())
        for tus, bas in (('pgdn', 2), ('home', 0), ('end', 2), ('up', 1), ('pgup', 0)):
            tus_vur(c, tus)
            gorunum(c, bas)
        tus_vur(c, 'esc')
        uygulama_hucre(c, 200, 32, ' ', arka=0x101f31)
        c.vurus('esc', 'ctrl', 'shift')
        kapat(c, konum, esc=False)
        c.shutdown()
    fat = Fat(veri.read())
    dizin = next(a for a in fat.directory(fat.root) if a.casefold() == 'resimler')
    assert sum(a.casefold().endswith('.png') for a in fat.get('/' + dizin)) == 3
    print('DALGA48 BİLDİRİM paneli sekiz gerçek bildirim, saat, sıra, kaydırma ve kapatma', flush=True)


def pano_gecmis_kos(w, nvme, sata, veri, elf, ornek):
    veri_yukle(w, veri, {'ayarlar': {'sistem.cfg': b'ekran=1280x800\n'},
                        '': {'masaustu.elf': elf.read_bytes()}})

    def pano_ac(c):
        tus_vur(c, 'v', 'meta_l')
        uygulama_hucre(c, 32, 32, 'Pano geçmişi', arka=gorunum139.PASIF)

    def surukle(c, x, y, hedef):
        git(c, x, y)
        dugme_bekle(c, True)
        git(c, x + 1, y)
        git(c, hedef, y)
        dugme_bekle(c, False)
        git(c, 1180, 640)

    with boot(w, nvme, nvme, sata, **ACILIS) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        konum = baslat(c)
        pano_ac(c)
        uygulama_hucre(c, 32, 48, 'Pano boş', arka=gorunum139.PASIF)
        tus_vur(c, 'ret')

        c.input('echo Pano')
        uygulama_hucre(c, *gorunum139.hucre(satir=1), 'Pano')
        x, y = gorunum139.hucre(satir=1)
        surukle(c, x+2, y+8, x+26)
        uygulama_hucre(c, *gorunum139.hucre(satir=1), 'Pano', on=gorunum139.IC, arka=gorunum139.ON)
        tus_vur(c, 'c', 'ctrl')
        tus_vur(c, 'f1', 'alt')
        for _ in range(2):
            tus_vur(c, 'down')
        tus_vur(c, 'ret')
        uygulama_hucre(c, *gorunum139.baslik(2), 'Düzenle', arka=gorunum139.ODAK)
        x, y = gorunum139.baslik(2)
        dx = 320
        surukle(c, x+40, y+4, x+40+dx)
        bx, by = gorunum139.belge(2)
        tus_vur(c, 'v', 'ctrl')
        uygulama_hucre(c, bx+dx, by, 'Pano')

        for i in range(1, 21):
            tus_vur(c, 'home')
            tus_vur(c, 'end', 'shift')
            tus_vur(c, 'backspace')
            if i == 1:
                tus_vur(c, 'dot')
                yaz(c, 'ev 01')
                uygulama_hucre(c, bx+dx, by, 'çev 01')
            else:
                yaz(c, f'pano {i:02d}')
            tus_vur(c, 'home', 'shift')
            tus_vur(c, 'c', 'ctrl')
        tus_vur(c, 'end')
        tus_vur(c, 'c', 'ctrl')
        pano_ac(c)
        uygulama_hucre(c, 32, 48, 'pano 20', arka=gorunum139.PNC_ODAK)
        tus_vur(c, 'down')
        uygulama_hucre(c, 32, 64, 'pano 19', arka=gorunum139.PNC_ODAK)
        tus_vur(c, 'esc')

        tikla(c, *gorunum139.baslik())
        tus_vur(c, 'v', 'ctrl')
        uygulama_hucre(c, *gorunum139.hucre(satir=2), '> pano 20', istem=True)
        tus_vur(c, 'c', 'ctrl')
        pano_ac(c)
        for _ in range(20):
            tus_vur(c, 'down')
        _, yol = uygulama_hucre(c, 32, 128, 'çev 01', arka=gorunum139.PNC_ODAK)
        ornek.write_bytes(yol.read_bytes())
        tus_vur(c, 'ret')
        tus_vur(c, 'v', 'ctrl')
        uygulama_hucre(c, *gorunum139.hucre(satir=3), '> çev 01', satirlar=2, istem=True)
        kirli_belgeyle_cik(c, konum, dx)
        c.shutdown()
    print('DALGA45 PANO OK boş, iptal, son 20 metin, Türkçe ve iki yönlü aktarım', flush=True)


def masa_yardim_kos(w, nvme, sata, veri, elf, ornek):
    from bekle import BeklemeAsimi

    veri_yukle(w, veri, {'ayarlar': {'sistem.cfg': b'ekran=1280x800\n',
                                    'menu': b'yardim\nterminal\nkapat\n'},
                        '': {'masaustu.elf': elf.read_bytes()}})

    x, y = gorunum139.yalin(2)

    def baslik(c):
        uygulama_hucre(c, *gorunum139.yalin(2, baslik=True), 'Masaüstü Yardım', arka=gorunum139.PNC_ODAK)

    def ilk(c):
        uygulama_hucre(c, x, y, 'Türkçe klavye düzenleri')
        uygulama_hucre(c, x, y+32, 'Türkçe Q ve Türkçe F düzenleri')
        return uygulama_hucre(c, x, y, 'AltGr ile @ € ~ | { } [ ] \\', satirlar=20)

    def sayfalarda_ara(c, metin):
        for _ in range(12):
            try:
                return uygulama_hucre(c, x, y, metin, satirlar=20, sure=.5)
            except BeklemeAsimi:
                tus_vur(c, 'pgdn')
        raise AssertionError(f'Yardım sayfalarında bulunamadı {metin!r}')

    with boot(w, nvme, nvme, sata, **ACILIS) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        konum = baslat(c)
        tus_vur(c, 'f1')
        uygulama_hucre(c, *gorunum139.baslik(), 'Terminal 1', arka=gorunum139.ODAK)
        tus_vur(c, 'f1', 'meta_l')
        baslik(c)
        _, yol = ilk(c)
        ornek.write_bytes(yol.read_bytes())
        tus_vur(c, 'x')
        tus_vur(c, 's', 'ctrl')
        ilk(c)
        sayfalarda_ara(c, 'Kilit ekranında F2  Yerel giriş ekranına döner.')
        sayfalarda_ara(c, '  metnini satır sayısı ve işlev adlarıyla açar.')
        sayfalarda_ara(c, 'Super+V  Oturumda kopyalanan son 20 metni açar.')
        sayfalarda_ara(c, 'İlk açılış  F2 önceki adıma döner.')
        sayfalarda_ara(c, '  kurulumu kapatır. F3 yüksek karşıtlığı, F4 büyük')
        _, yol = sayfalarda_ara(c, "Ayarlar'da Ekran  Sol ve Sağ aday kipi seçer.")
        ornek.with_suffix('.kurulum.ppm').write_bytes(yol.read_bytes())
        sayfalarda_ara(c, 'Günlük uygulamalar')
        sayfalarda_ara(c, 'Takvim bugünü RTC saatinden alır.')
        tus_vur(c, 'f1', 'meta_l')
        uygulama_hucre(c, x, y, 'Günlük uygulamalar', satirlar=20)
        sayfalarda_ara(c, 'Metin tarayıcıda Ctrl+L adresi seçer.')
        sayfalarda_ara(c, "Düzenle'de Ctrl+F metin arar.")
        sayfalarda_ara(c, 'Otomatik güvenli kip, art arda iki açılışta')
        tus_vur(c, 'esc')
        uygulama_hucre(c, *gorunum139.baslik(), 'Terminal 1', arka=gorunum139.ODAK)
        tus_vur(c, 'f1', 'alt')
        tus_vur(c, 'ret')
        baslik(c)
        ilk(c)
        tus_vur(c, 'esc')
        kapat(c, konum)
        c.shutdown()
    print('DALGA45 YARDIM OK klavye, kısayollar, uygulamalar, salt okuma, menü ve Esc', flush=True)


def olcekli_profil_kos(w, nvme, sata, veri, elf, ornek):
    from dalga43_profil import kare_profili

    fiziksel = (1920, 1080)
    veri_yukle(w, veri, {'ayarlar': {'sistem.cfg': b'ekran=1920x1080\narayuz_olcegi=150\n',
                                    'erisim': b'28\n'},
                        '': {'masaustu.elf': elf.read_bytes()}})
    profil = kare_profili(elf, True, olcek=True)
    glif = gri_metin('>')
    _, sol8, ust8, en, boy = gorunum139.pencere(1280, 720, 8)
    birlesim = (en+12)*boy*9//4
    saat_x = (1280-72)*3//2
    saat_y = gorunum139.cubuk(720)*3//2
    basamak, saat_yuk = 8*3//2, 16*3//2
    saat_gen = 8*basamak

    def saat_pikselleri(veri):
        gen, _ = fiziksel
        return b''.join(veri[(y * gen + saat_x) * 3:(y * gen + saat_x + saat_gen) * 3]
                        for y in range(saat_y, saat_y + saat_yuk))

    def terminal(c, kimlik, dx=0):
        sol, ust = gorunum139.hucre(kimlik, yuk=720)
        sol += dx
        x, y = (sol * 3 + 1) // 2, (ust * 3 + 1) // 2

        def piksel(i, j):
            s = ((y + j) * 2 // 3 - ust) * 16 + (x + i) * 2 // 3 - sol
            return glif[s*3:s*3+3]

        return piksel_alani(c, x, y, 24, 48, piksel, 'Ölçekli terminal gri glifi', boyut=fiziksel)

    olcumler, sureler, alanlar = [], [], []
    with boot(w, nvme, nvme, sata, **{**ACILIS, 'gop_coz': fiziksel}) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        konum = len(c.output())
        c.input(KOMUT)
        terminal(c, 1)
        for kimlik in range(2, 9):
            tus_vur(c, 't', 'alt')
            terminal(c, kimlik)

        git(c, (sol8+40)*3//2, (ust8+12)*3//2)
        dugme_bekle(c, True)
        profil(c, 0, basma=True)
        onceki_alan, tekrar = None, 0

        def hazir():
            nonlocal onceki_alan, tekrar
            simdi = c.sayi('ksv_sunulan_piksel')
            tekrar = tekrar + 1 if simdi == onceki_alan else 0
            onceki_alan = simdi
            return tekrar >= 3

        bekle('Sürükleme başlamadan sunumun durulması', hazir, sure=3, aralik=.04, surec=p)
        gen, yuk = fiziksel
        ppm_boy = gen * yuk * 3
        onceki_saat = saat_pikselleri(terminal(c, 8).read_bytes()[-ppm_boy:])
        for i in range(1, 13):
            alan = c.sayi('ksv_sunulan_piksel')
            bas = perf_counter()
            fare_olayi(c, 'rel', axis='x', value=18)
            yol = terminal(c, 8, i * 12)
            sureler.append((perf_counter() - bas) * 1000)
            olcumler.append(profil(c, i))
            donen = c.sayi('ksv_sunulan_piksel') - alan
            saat = saat_pikselleri(yol.read_bytes()[-ppm_boy:])
            if donen != birlesim:
                # Saat yenilemesi sürükleme ile aynı aralığa denk gelebilir.
                _, _, veri = screendump(c.q.f, w/'profil-saat.ppm', c.q.response)
                saat = saat_pikselleri(veri)
                # masa_saat_fark saniyenin bir veya iki basamağını,
                # dakika değişince sekiz hücreyi sunar. Alanı sayaca
                # bakmadan, iki görüntüde değişen ilk hücreden hesapla.
                fark = {k//3 % saat_gen // basamak
                        for k, (a, b) in enumerate(zip(onceki_saat, saat, strict=True)) if a != b}
                assert fark, (i, donen)
                adet = 8 if min(fark) < 6 else 8-min(fark)
                ek = adet*basamak*saat_yuk
                assert donen == birlesim + ek, (i, donen, fark, ek)
                donen -= ek
                print(f'DALGA45 PROFIL kare {i}: saat yenilemesi {ek} piksel', flush=True)
            alanlar.append(donen)
            onceki_saat = saat
        fare_olayi(c, 'rel', axis='x', value=2)
        terminal(c, 8, 145)
        fare_olayi(c, 'rel', axis='x', value=18)
        terminal(c, 8, 157)
        dugme_bekle(c, False)
        ornek.write_bytes(yol.read_bytes())
        c.vurus('esc', 'ctrl', 'shift')
        kapat(c, konum, esc=False)
        c.shutdown()

    assert alanlar == [birlesim] * 12, alanlar
    asamalar = ' '.join(f'{ad}={median(ornekler):.0f}'
                       for ad, ornekler in zip(('girdi', 'düzen', 'çizim', 'sunum', 'ölçek'), zip(*olcumler)))
    print(f'DALGA45 PROFIL OK 12 kare, piksel={min(alanlar)}..{max(alanlar)}, '
          f'QMP medyan={median(sureler):.1f} ms, en uzun={max(sureler):.1f} ms, '
          f'TSC medyanları {asamalar}', flush=True)


def bilimsel_hesap_kos(w, nvme, sata, veri, elf, ornek):
    veri_yukle(w, veri, {'ayarlar': {'sistem.cfg': b'ekran=1280x800\n',
                                    'menu': b'hesapla\nterminal\nkapat\n'},
                        '': {'masaustu.elf': elf.read_bytes()}})
    noktalama = {'(': ('8', 'shift'), ')': ('9', 'shift'), '+': ('4', 'shift'),
                 '*': ('minus',), '-': ('equal',), ',': ('backslash',)}

    def hesap(c, ifade):
        for harf in ifade:
            if harf in noktalama:
                tus_vur(c, *noktalama[harf])
            else:
                yaz(c, harf)
        tus_vur(c, 'ret')

    def satir(c, yazi):
        return uygulama_hucre(c, *gorunum139.yalin(2), yazi, satirlar=8)

    with boot(w, nvme, nvme, sata, **ACILIS) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        konum = baslat(c)
        tus_vur(c, 'f1', 'alt')
        tus_vur(c, 'ret')
        uygulama_hucre(c, *gorunum139.yalin(2, baslik=True), 'Hesap makinesi', arka=gorunum139.PNC_ODAK)
        hesap(c, '2+3*4')
        satir(c, '= 14')
        tus_vur(c, 'f2')
        satir(c, 'Bilimsel kip')
        hesap(c, 'kok(2)')
        satir(c, '= 1.414')
        hesap(c, 'sin(30)+cos(60)')
        satir(c, '= 1 ')
        hesap(c, 'us(2,-3)')
        satir(c, '= 0.125')
        tus_vur(c, 'up')
        uygulama_hucre(c, *gorunum139.yalin(2, satir=7), '> us(2,-3)')
        tus_vur(c, 'up')
        _, yol = uygulama_hucre(c, *gorunum139.yalin(2, satir=7), '> sin(30)+cos(60)')
        ornek.write_bytes(yol.read_bytes())
        tus_vur(c, 'down')
        uygulama_hucre(c, *gorunum139.yalin(2, satir=7), '> us(2,-3)')
        tus_vur(c, 'up')
        tus_vur(c, 'ret')
        hesap(c, 'kok(-1)')
        satir(c, 'negatif karekok')
        tus_vur(c, 'f2')
        satir(c, 'Temel kip')
        hesap(c, '1/2')
        satir(c, '= 0 ')
        c.vurus('esc', 'ctrl', 'shift')
        kapat(c, konum, esc=False)
        c.shutdown()
    print('DALGA45 HESAP OK temel ve bilimsel kip, hata ve ifade geçmişi', flush=True)


def notlar_markdown_kos(w, nvme, sata, veri, elf, ornek):
    defter = ('N\ta\t# Başlık\nN\ta\t- Liste **kalın**\nN\ta\tDüz **açık\nN\tb\tBaşka\n').encode()
    veri_yukle(w, veri, {'ayarlar': {'sistem.cfg': b'ekran=1280x800\n'},
                        '': {'masaustu.elf': elf.read_bytes(), 'notlar.elf': (w/'notlar.elf').read_bytes(),
                             '.notlar.tsv': defter}})

    def listele(c, kip):
        yaz(c, 'calistir /ev/notlar.elf listele ')
        if kip:
            tus_vur(c, 'equal')
            tus_vur(c, 'equal')
            yaz(c, 'markdown ')
        yaz(c, 'a')
        tus_vur(c, 'ret')

    with boot(w, nvme, nvme, sata, **ACILIS) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        konum = baslat(c)
        x, y0 = gorunum139.hucre()
        c.input('cd /ev')
        uygulama_hucre(c, x, y0+16, '> ', satirlar=6)
        listele(c, False)
        uygulama_hucre(c, x, y0, 'N [a] # Başlık', satirlar=28)
        uygulama_hucre(c, x, y0, 'N [a] - Liste **kalın**', satirlar=28)
        uygulama_hucre(c, x, y0, '> ', satirlar=28)
        listele(c, True)
        y, _ = uygulama_hucre(c, x+6*8, y0, 'Başlık', on=gorunum139.DIZIN, satirlar=28)
        uygulama_hucre(c, x+6*8, y+16, '• Liste ')
        uygulama_hucre(c, x+14*8, y+16, 'kalın', on=gorunum139.BEYAZ)
        _, yol = uygulama_hucre(c, x+6*8, y+32, 'Düz **açık')
        ornek.write_bytes(yol.read_bytes())
        c.vurus('esc', 'ctrl', 'shift')
        kapat(c, konum, esc=False)
        c.shutdown()
    fat = Fat(veri.read())
    ad = next(a for a in fat.directory(fat.root) if a.casefold() == '.notlar.tsv')
    assert fat.get('/'+ad) == defter
    print('DALGA45 NOTLAR OK başlık, liste, kalın vurgu, açık işaret ve kaynak kaydı', flush=True)


def simge_dose_kos(w, nvme, sata, veri, elf, ornek):
    veri_yukle(w, veri, {'ayarlar': {'sistem.cfg': b'ekran=1280x800\n'},
                        '': {'masaustu.elf': elf.read_bytes()}})

    # Yeniden açılan iki pencerenin de dışında bir hücre seç.
    hedef = gorunum139.simge(14, 3)
    merkez = (hedef[0]+28, hedef[1]+12)

    def ikon(c, x, y, *, secili=False):
        def renk(i, j):
            if i in (0, 27) or j in (0, 27):
                return bytes.fromhex('326fb2')
            if 6 <= i <= 10 and j in (7 + i - 6, 15 - (i - 6)):
                return bytes.fromhex('e6eef5')
            return bytes.fromhex('17283b')
        piksel_alani(c, x+16, y, 28, 28, renk, 'Terminal simgesinin hizalanmış gövdesi')
        return uygulama_hucre(c, x, y+32, 'Terminal',
                              on=gorunum139.BEYAZ if secili else gorunum139.ON,
                              arka=gorunum139.SECIM if secili else gorunum139.duvar_rengi(y+32))

    def eski_yer(c):
        piksel_alani(c, 32, 16, 28, 28,
                     lambda i, j: gorunum139.duvar_rengi(16+j).to_bytes(3, 'big'), 'Eski simge alanı')

    def surukle(c, ilk, son, *, iptal=False):
        git(c, *ilk)
        dugme_bekle(c, True)
        git(c, *son)
        if iptal:
            tus_vur(c, 'esc')
        dugme_bekle(c, False)
        git(c, 1180, 640)

    with boot(w, nvme, nvme, sata, **ACILIS) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        konum = baslat(c)
        ikon(c, *gorunum139.simge())
        # Taşınan simgeyi incelemek için terminali küçült.
        tikla(c, 104, 788)
        surukle(c, (44, 28), (merkez[0]+7, merkez[1]+5))
        ikon(c, *hedef, secili=True)
        eski_yer(c)
        surukle(c, merkez, (45, 109))
        ikon(c, *hedef, secili=True)
        surukle(c, merkez, (630, 340), iptal=True)
        ikon(c, *hedef, secili=True)
        piksel_kontrol(c, ((32, 88, 0x69859e), (34, 90, gorunum139.ON)))
        git(c, *merkez)
        for _ in range(2):
            dugme_bekle(c, True)
            dugme_bekle(c, False)
        uygulama_hucre(c, *gorunum139.baslik(2), 'Terminal 2', arka=gorunum139.ODAK)
        git(c, 1180, 640)
        c.vurus('esc', 'ctrl', 'shift')
        kapat(c, konum, esc=False)
        c.shutdown()

    fat = Fat(veri.read())
    ad = next(a for a in fat.directory(fat.root) if a.casefold() == '.masa_simgeleri')
    assert fat.get('/'+ad) == struct.pack('<4Q', *hedef, *gorunum139.simge(satir=1))
    with boot(w, nvme, nvme, sata, **ACILIS) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        konum = len(c.output())
        c.input(KOMUT)
        _, yol = ikon(c, *hedef)
        ornek.write_bytes(yol.read_bytes())
        eski_yer(c)
        c.vurus('esc', 'ctrl', 'shift')
        kapat(c, konum, esc=False)
        c.shutdown()
    print('DALGA45 SİMGE OK taşıma, ızgaraya hizalama, dolu hedef, iptal, çift tıklama ve yeniden açılış', flush=True)


def otomatik_tema_kos(w, nvme, sata, veri, elf, ornek):
    from program15_kahin import rtc_yolu

    veri_yukle(w, veri, {'ayarlar': {'sistem.cfg': b'ekran=1280x800\nsaat_dilimi=+03:00\ntema=otomatik\n',
                                    'erisim': b'13\n'},
                        '': {'masaustu.elf': elf.read_bytes()}})
    koyu = dict(on=gorunum139.ON, arka=0x0c1119)
    acik = dict(on=0x101820, arka=0xf2f5f8)

    def rtc_saat(q, rtc):
        return q.call('qom-get', {'path': rtc, 'property': 'date'})['tm_hour']

    def cik(c, konum):
        c.vurus('esc', 'ctrl', 'shift')
        kapat(c, konum, esc=False)
        c.shutdown()

    with boot(w, nvme, nvme, sata, rtc_baslangic=RTC.replace(hour=3, minute=59, second=32),
              **ACILIS) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        konum = len(c.output())
        c.input(KOMUT)
        rtc = rtc_yolu(q)
        uygulama_hucre(c, *gorunum139.hucre(), '> ', **koyu)
        piksel_kontrol(c, ((400, 790, 0x151b25),))
        assert rtc_saat(q, rtc) == 3, 'Koyu tema yerel 07:00 öncesinde doğrulanmalı'
        uygulama_hucre(c, *gorunum139.hucre(), '> ', sure=35, **acik)
        assert rtc_saat(q, rtc) == 4, 'Açık tema yerel 07:00 sonrasında görünmeli'
        yol = piksel_kontrol(c, ((400, 790, 0xd5e0e9),))
        ornek.write_bytes(yol.read_bytes())
        ayarlar_ac(c)
        tus_vur(c, 'f11')
        uygulama_hucre(c, *gorunum139.ayar(2, 1, deger=True), 'Açık  F3', **acik)
        tus_vur(c, 'f11')
        uygulama_hucre(c, *gorunum139.ayar(2, 1, deger=True), 'Otomatik  F11', **acik)
        tus_vur(c, 'f4', 'alt')
        cik(c, konum)

    kayit = ayar_dosyasi(Fat(veri.read()), 'sistem.cfg')
    assert b'tema=otomatik\n' in kayit, kayit
    aksam = {**ACILIS, 'rtc_baslangic': RTC.replace(hour=16, minute=0, second=0)}
    with boot(w, nvme, nvme, sata, **aksam) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        konum = len(c.output())
        c.input(KOMUT)
        uygulama_hucre(c, *gorunum139.hucre(), '> ', **koyu)
        ayarlar_ac(c)
        uygulama_hucre(c, *gorunum139.ayar(2, 1, deger=True), 'Otomatik  F11', **koyu)
        tus_vur(c, 'f11')
        uygulama_hucre(c, *gorunum139.ayar(2, 1, deger=True), 'Açık  F3', **acik)
        tus_vur(c, 'f4', 'alt')
        cik(c, konum)

    fat = Fat(veri.read())
    kayit = ayar_dosyasi(fat, 'sistem.cfg')
    assert b'saat_dilimi=+03:00\n' in kayit and b'tema=' not in kayit, kayit
    assert ayar_dosyasi(fat, 'erisim') == b'13\n'
    with boot(w, nvme, nvme, sata, **aksam) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        konum = baslat(c, acik=True)
        cik(c, konum)
    print('DALGA45 OTOMATİK TEMA OK yerel 07:00 geçişi, 19:00, F11, kalıcılık ve elle seçilen tema', flush=True)


def esp_kopya_kos(w, nvme, sata, veri, elf, ornek):
    veri_yukle(w, veri, {"ayarlar": {"sistem.cfg": b"ekran=1280x800\n"},
                        "": {"masaustu.elf": elf.read_bytes()}})
    esp = nvme
    kaynak = "/EFI/BOOT/BOOTX64.EFI"
    orijinal = Fat(esp.read()).get(kaynak)
    sec = {**ACILIS, "ag_aygitlari": ("-nic", "none")}
    with boot(w, nvme, nvme, sata, **sec) as (q, p, seri):
        c = acilis_konsolu(w, q, p, seri)
        assert b"HATA" not in komut(c, "cd /diskler/nvme0p1/EFI/BOOT")
        c.expected = c.output()
        konum = baslat(c)
        tus_vur(c, "f1", "alt")
        tus_vur(c, "down")
        tus_vur(c, "ret")
        uygulama_hucre(c, *gorunum139.baslik(2), "Dosyalar", arka=gorunum139.ODAK)
        x, ilk = gorunum139.dosya()
        y, _ = uygulama_hucre(c, x, ilk, "BOOTX64.EFI", satirlar=6)
        tikla(c, x+12, y + 8)
        tus_vur(c, "f5")
        _, yol = uygulama_hucre(c, *gorunum139.istem(), "Kopyala hedefi: ", arka=gorunum139.ALT)
        ornek.write_bytes(yol.read_bytes())
        c.input("/ev/boot-kopya.efi")
        uygulama_hucre(c, *gorunum139.durum(), "İşlem tamamlandı", arka=gorunum139.ALT)
        kapat(c, konum)
        c.shutdown()
    assert Fat(esp.read()).get(kaynak) == orijinal
    fat = Fat(veri.read())
    ad = next((ad for ad in fat.directory(fat.root) if ad.casefold() == "boot-kopya.efi"), None)
    assert ad is not None, "EFI kopyası hedef bölümde yok"
    assert fat.get("/" + ad) == orijinal
    fat.verify_info()
    print("DALGA47 DOSYALAR ESP kopyası ve konak içerik denetimi", flush=True)


def arsiv_kos(w, nvme, sata, veri, elf, ornek):
    from io import BytesIO
    from tarfile import TarFile, TarInfo
    from zipfile import ZIP_DEFLATED, ZipFile

    cikti_zip = bytes(range(256)) * 13
    cikti_tar = b'tar\x00verisi\xff' * 233
    zip_akis = BytesIO()
    with ZipFile(zip_akis, 'w', compression=ZIP_DEFLATED) as z:
        z.writestr('ilk.bin', b'Ilk dosya')
        z.writestr('ic/ikinci.bin', cikti_zip)
    tar_akis = BytesIO()
    with TarFile.open(fileobj=tar_akis, mode='w') as tar:
        girdi = TarInfo('ust/tar-veri.bin')
        girdi.size = len(cikti_tar)
        tar.addfile(girdi, BytesIO(cikti_tar))
    zip_baytlari = zip_akis.getvalue()
    veri_yukle(w, veri, {'ayarlar': {'sistem.cfg': b'ekran=1280x800\n'},
                        '': {'masaustu.elf': elf.read_bytes()},
                        'arsiv': {'deneme.zip': zip_baytlari, 'deneme.tar': tar_akis.getvalue(),
                                  'bozuk.zip': zip_baytlari[:-8]}})

    def ac(c, ad):
        y, _ = uygulama_hucre(c, *gorunum139.dosya(), ad, satirlar=10)
        tikla(c, gorunum139.dosya()[0]+12, y + 8)
        tus_vur(c, 'ret')
        uygulama_hucre(c, *gorunum139.yalin(3, baslik=True), 'Arşiv yöneticisi', arka=gorunum139.PNC_ODAK)

    sec = {**ACILIS, 'ag_aygitlari': ('-nic', 'none')}
    with boot(w, nvme, nvme, sata, **sec) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        konum = baslat(c)
        tus_vur(c, 'f1', 'alt')
        tus_vur(c, 'down')
        tus_vur(c, 'ret')
        uygulama_hucre(c, *gorunum139.baslik(2), 'Dosyalar', arka=gorunum139.ODAK)
        y, _ = uygulama_hucre(c, *gorunum139.dosya(), 'ARSIV/', on=gorunum139.DIZIN, satirlar=10)
        tikla(c, gorunum139.dosya()[0]+12, y + 8)
        tus_vur(c, 'ret')
        ac(c, 'deneme.zip')
        uygulama_hucre(c, *gorunum139.yalin(3, satir=1), 'ilk.bin', arka=gorunum139.PANEL)
        uygulama_hucre(c, *gorunum139.yalin(3, satir=2), 'ic/ikinci.bin', arka=gorunum139.IC)
        tus_vur(c, 'down')
        tus_vur(c, 'ret')
        _, ekran = uygulama_hucre(c, *gorunum139.yalin(3, satir=3), 'Dosya çıkarıldı', arka=gorunum139.ALT, satirlar=22)
        ornek.write_bytes(ekran.read_bytes())
        tus_vur(c, 'ret')
        uygulama_hucre(c, *gorunum139.yalin(3, satir=3), 'Hedef zaten var', arka=gorunum139.ALT, satirlar=22)
        tikla(c, 645, 91)
        ac(c, 'deneme.tar')
        uygulama_hucre(c, *gorunum139.yalin(3, satir=1), 'ust/tar-veri.bin', arka=gorunum139.PANEL)
        tus_vur(c, 'ret')
        uygulama_hucre(c, *gorunum139.yalin(3, satir=3), 'Dosya çıkarıldı', arka=gorunum139.ALT, satirlar=22)
        tikla(c, 645, 91)
        ac(c, 'bozuk.zip')
        uygulama_hucre(c, *gorunum139.yalin(3, satir=1), 'Bozuk veya desteklenmeyen ZIP', arka=gorunum139.ALT, satirlar=22)
        tikla(c, 645, 91)
        kapat(c, konum)
        c.shutdown()
    fat = Fat(veri.read())
    assert fat.get('/ARSIV/ikinci.bin') == cikti_zip
    assert fat.get('/ARSIV/tar-veri.bin') == cikti_tar
    assert not any(ad.casefold() == 'ilk.bin' for ad in fat.get('/ARSIV'))
    print('DALGA49 ARŞİV OK ZIP ve TAR üyesi, bozuk ZIP, üzerine yazma koruması', flush=True)


def arama_d49_kos(w, nvme, sata, veri, elf, ornek):
    dosyalar = {f'f{i:03}.txt': b'Bos satir\n' for i in range(384)}
    dosyalar['z-esik.txt'] = b'Son-Kayit-42\n'
    turkce = {'a-katli.txt': b'x' * 1023 + 'İSTANBUL\n'.encode(),
              'b-noktasiz.txt': b'ISTANBUL\n'}
    veri_yukle(w, veri, {'ayarlar': {'sistem.cfg': b'ekran=1280x800\n'},
                        '': {'masaustu.elf': elf.read_bytes()},
                        'turkce': turkce, 'olcek': dosyalar})
    sec = {**ACILIS, 'ag_aygitlari': ('-nic', 'none')}
    with boot(w, nvme, nvme, sata, **sec) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        konum = baslat(c)
        tus_vur(c, 'f1', 'alt')
        tus_vur(c, 'down')
        tus_vur(c, 'ret')
        uygulama_hucre(c, *gorunum139.baslik(2), 'Dosyalar', arka=gorunum139.ODAK)
        y, _ = uygulama_hucre(c, *gorunum139.dosya(), 'TURKCE/', on=gorunum139.DIZIN, satirlar=10)
        tikla(c, gorunum139.dosya()[0]+12, y + 8)
        tus_vur(c, 'ret')
        tus_vur(c, 'f', 'ctrl')
        uygulama_hucre(c, *gorunum139.yalin(3, baslik=True), 'Dosya arama', arka=gorunum139.PNC_ODAK)
        uygulama_hucre(c, *gorunum139.yalin(3, satir=1), '/ev/TURKCE')
        tus_vur(c, 'f2')
        c.input('istanbul')
        uygulama_hucre(c, *gorunum139.yalin(3, satir=2), '1 sonuç  istanbul')
        uygulama_hucre(c, *gorunum139.yalin(3, satir=3), '/ev/TURKCE/a-katli.txt', arka=gorunum139.PANEL)
        tus_vur(c, 'l', 'ctrl')
        c.input('/ev/olcek')
        tus_vur(c, 'f2')
        bas = perf_counter()
        c.input('Z-Esik')
        _, ekran = uygulama_hucre(c, *gorunum139.yalin(3, satir=3), '/ev/olcek/z-esik.txt', arka=gorunum139.PANEL)
        sure = perf_counter() - bas
        ornek.write_bytes(ekran.read_bytes())
        kapat(c, konum)
        c.shutdown()
    print(f'DALGA49 ARAMA OK {len(dosyalar)} dosya, Türkçe ve blok sınırı, süre={sure:.3f} sn')


def ayar_efi_kos(w, nvme, sata, veri, elf, ornek):
    from dalga12_imaj import SECTOR
    from tani_esp import tani_esp

    # EFI ayarı yazma deneyi için yazılabilir çıkarılabilir ESP kullan.
    esp = nvme
    once = b'# QMP ayar kopru\nntp=acik\nag_log=kapali\n'
    with esp.disk.open('r+b') as f:
        f.seek(esp.start * SECTOR)
        f.write(tani_esp(esp.read(), ayar=once))
    veri_yukle(w, veri, {'ayarlar': {'sistem.cfg': b'ekran=1280x800\n'},
                        '': {'masaustu.elf': elf.read_bytes()}})
    acilis = {**USB_ACILIS, 'ag_aygitlari': ('-nic', 'none')}
    with boot(w, nvme, nvme, sata, **acilis) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        assert int.from_bytes(c.mem(c.symbols['ag_ntp_oto'], 4), 'little') == 1
        konum = baslat(c)
        ayarlar_ac(c)
        uygulama_hucre(c, *gorunum139.durum(), 'Sistem ayarları', arka=gorunum139.ALT)

        def yaz_ayar(ad, deger, sonuc):
            tus_vur(c, 'f12')
            x, y = gorunum139.durum()
            uygulama_hucre(c, x, y-16, 'AYAR.TXT anahtar=değer')
            uygulama_hucre(c, *gorunum139.istem(), '> ', arka=gorunum139.ALT)
            from uefi_kabuk_kahin import keys
            for harf in ad:
                tus, shift = ('equal', True) if harf == '_' else keys(harf)
                c.vurus(tus, 'shift' if shift else None)
            c.vurus('0', 'shift')
            c.input(deger)
            if sonuc.startswith('Geçersiz'):
                uygulama_hucre(c, *gorunum139.kutu(1280, 800), sonuc,
                               on=gorunum139.HATA_ON, arka=gorunum139.HATA)
                tus_vur(c, 'esc')
            else:
                uygulama_hucre(c, *gorunum139.durum(), sonuc, arka=gorunum139.ALT)

        yaz_ayar('ntp', 'gecersiz', 'Geçersiz açılış ayarı')
        assert Fat(esp.read()).get('/EFI/KEMGU/AYAR.TXT') == once
        yaz_ayar('ntp', 'kapali', 'Açılış ayarı kaydedildi')
        yaz_ayar('surucu_kapali', 'hda', 'Açılış ayarı kaydedildi')
        screendump(q.f, ornek, q.response)
        tikla(c, *gorunum139.kapat(2))
        kapat(c, konum)
        c.shutdown()
    beklenen = b'# QMP ayar kopru\nag_log=kapali\nntp=kapali\nsurucu_kapali=hda\n'
    assert Fat(esp.read()).get('/EFI/KEMGU/AYAR.TXT') == beklenen
    with boot(w, nvme, nvme, sata, **acilis) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        assert int.from_bytes(c.mem(c.symbols['ag_ntp_oto'], 4), 'little') == 0
        c.shutdown()
    print('Ayarlar EFI OK: geçersiz giriş diske yazılmadı, NTP yeniden açılışta kapalı, diğer satırlar korundu', flush=True)


def ag_ayar_kos(w, nvme, sata, veri, elf, ornek):
    from ipaddress import IPv4Address

    from ag_es import dhcp_secenekleri
    from dalga12_imaj import SECTOR
    from pcap_oku import pcap_kayitlari
    from tani_esp import tani_esp

    # EFI ayarı yazma deneyi için yazılabilir çıkarılabilir ESP kullan.
    esp = nvme
    once = b'# Ayarlar ag sekmesi\nntp=kapali\n'
    with esp.disk.open('r+b') as f:
        f.seek(esp.start * SECTOR)
        f.write(tani_esp(esp.read(), ayar=once))
    veri_yukle(w, veri, {'ayarlar': {'sistem.cfg': b'ekran=1280x800\n'},
                        '': {'masaustu.elf': elf.read_bytes(), 'ping.elf': (w / 'ping.elf').read_bytes()}})
    profil = '10.61.0.42/24 10.61.0.2 10.61.0.3 10.61.0.4'
    cihaz = ('-netdev', 'user,id=ag,net=10.61.0.0/24,restrict=on', '-device', 'e1000,netdev=ag,id=agkart')

    def acilis(ad):
        pcap = f'filter-dump,id=tel,netdev=ag,file={w / (ad + ".pcap")}'
        return {**USB_ACILIS, 'ag_aygitlari': (*cihaz, '-object', pcap)}

    def satir(c, i, metin):
        uygulama_hucre(c, *gorunum139.hucre(2, satir=i), metin)

    def paketler(ad):
        with (w / f'{ad}.pcap').open('rb') as f:
            return list(pcap_kayitlari(f))

    with boot(w, nvme, nvme, sata, **acilis('dhcp')) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        bekle('DHCP kirası', lambda: c.mem(c.sayi('ag_l5'),4), lambda b: int.from_bytes(b,'little')==3,
              sure=15, surec=p)
        assert b'DHCP 3 ip 10.61.0.15' in komut(c, 'ag durum')
        konum = baslat(c)
        ayarlar_ac(c)
        tus_vur(c, 'f1')
        satir(c, 1, 'e1000  Bağlı')
        satir(c, 2, 'lo  127.0.0.1/8')
        satir(c, 5, 'IPv4  10.61.0.15/24')
        satir(c, 8, 'Kip: DHCP')
        tikla(c, *gorunum139.hucre(2, 2, 4))
        c.input('10.61.0.42/255.0.255.0 10.61.0.2 10.61.0.3')
        uygulama_hucre(c, *gorunum139.kutu(1280, 800), 'Geçersiz ağ ayarı',
                       on=gorunum139.HATA_ON, arka=gorunum139.HATA)
        tus_vur(c, 'esc')
        assert Fat(esp.read()).get('/EFI/KEMGU/AYAR.TXT') == once
        tikla(c, *gorunum139.hucre(2, 2, 4))
        c.input('10.61.0.42/255.255.255.0 10.61.0.2 10.61.0.3 10.61.0.4')
        satir(c, 8, 'Ağ ayarı kaydedildi')
        satir(c, 5, 'IPv4  10.61.0.42/24')
        satir(c, 7, 'DNS  10.61.0.3')
        satir(c, 9, 'DNS2  10.61.0.4')
        satir(c, 10, 'Bağlantıyı test et')
        tikla(c, *gorunum139.hucre(2, 2, 10))
        satir(c, 8, 'Ağ geçidi yanıt verdi')
        q.call('set_link', {'name': 'agkart', 'up': False})
        bekle('Ethernet bağlantısı kesildi', lambda: c.mem(c.symbols['ag_son_link'], 4),
              lambda b: int.from_bytes(b, 'little') == 1, surec=p)
        tikla(c, *gorunum139.hucre(2, 2, 10))
        satir(c, 8, 'Bağlantı yok')
        q.call('set_link', {'name': 'agkart', 'up': True})
        bekle('Ethernet yeniden bağlandı', lambda: c.mem(c.symbols['ag_son_link'], 4),
              lambda b: int.from_bytes(b, 'little') == 2, surec=p)
        tikla(c, *gorunum139.hucre(2, 2, 10))
        satir(c, 8, 'Ağ geçidi yanıt verdi')
        screendump(q.f, ornek, q.response)
        tus_vur(c, 'f1')
        tikla(c, *gorunum139.kapat(2))
        kapat(c, konum)
        c.shutdown()
    assert Fat(esp.read()).get('/EFI/KEMGU/AYAR.TXT') == once + f'ag_ipv4={profil}\n'.encode()
    dhcp = [dhcp_secenekleri(k.yuk[8:])[53][0] for k in paketler('dhcp')
            if (k.kaynak_port, k.hedef_port) in ((67, 68), (68, 67))]
    assert [1, 2, 3, 5] == dhcp[:4], dhcp
    ping = [k for k in paketler('dhcp') if k.icmp_tur == 8 and k.ip_kaynak == IPv4Address('10.61.0.42').packed]
    assert len(ping) == 2 and all(k.ip_hedef == IPv4Address('10.61.0.2').packed for k in ping), ping

    with boot(w, nvme, nvme, sata, **acilis('sabit')) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        assert b'10.61.0.42/24' in komut(c, 'ag adres')
        assert c.sayi('ag_ayar_dns2') == int(IPv4Address('10.61.0.4'))
        ping = komut(c, 'calistir /ev/ping.elf 10.61.0.2 1 0 1000')
        assert b'PING alinan 1 / 1' in ping, ping
        c.expected = c.output()
        c.shutdown()
    sabit = IPv4Address('10.61.0.42').packed
    assert any(k.icmp_tur==8 and k.ip_kaynak==sabit for k in paketler('sabit'))
    print('DALGA50 Ağ ayarları: DHCP, yanlış maske, ESP kalıcılığı ve statik ping doğrulandı', flush=True)


def ag_durum_kos(w, nvme, sata, veri, elf, ornek):
    veri_yukle(w, veri, {'ayarlar': {'sistem.cfg': b'ekran=1280x800\n'},
                        '': {'masaustu.elf': elf.read_bytes()}})
    acilis = {**ACILIS, 'ag_aygitlari': (*AG[:-1], 'e1000,id=nic,netdev=ag')}

    def simge(c, durum):
        arka = bytes.fromhex('223249')
        renk = bytes.fromhex({'bagli': '68ce96', 'baglantisiz': 'ed9998', 'ip-yok': 'f2b45d'}[durum])

        def gozle():
            gen, yuk, rgb = screendump(c.q.f, w / 'ag-cubuk.ppm', c.q.response)
            ofset = gen - 640
            for y in range(6, 19):
                if durum == 'baglantisiz':
                    kolonlar = {511 + y - 8, 519 - (y - 8)} if 8 <= y < 17 else set()
                else:
                    kolonlar = {509 + 4 * i + j for i in range(3) for j in range(3) if 14 - 4 * i <= y < 18}
                for x in range(509, 520):
                    p = ((yuk - 24 + y) * gen + ofset + x) * 3
                    if bytes(rgb[p:p+3]) != (renk if x in kolonlar else arka):
                        return False
            return True

        bekle(f'Görev çubuğu {durum}', gozle, sure=12, surec=c.p)

    with boot(w, nvme, nvme, sata, **acilis) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        bekle('DHCP kirası', lambda: c.mem(c.sayi('ag_l5'),4), lambda b: int.from_bytes(b,'little')==3,
              sure=15, surec=p)
        assert b'AG DURUM bagli\n' in komut(c, 'ag durum')
        konum = baslat(c)
        simge(c, 'bagli')
        q.call('set_link', {'name': 'nic', 'up': False})
        simge(c, 'baglantisiz')
        kapat(c, konum)
        assert b'AG DURUM baglantisiz\n' in komut(c, 'ag durum')
        q.call('set_link', {'name': 'nic', 'up': True})
        komut(c, 'ag dhcp kapat')
        assert b'AG DURUM ip-yok\n' in komut(c, 'ag durum')
        konum = baslat(c)
        simge(c, 'ip-yok')
        screendump(q.f, ornek, q.response)
        kapat(c, konum)
        c.shutdown()
    print('DALGA50 Ağ durumu: görev çubuğu ve kabuk üç durumu doğruladı', flush=True)


def yerel_giris_kos(w, nvme, sata, veri, elf, ornek):
    from hashlib import sha256

    parola = 'gizli491'
    tuz = '0123456789abcdef0123456789abcdef'
    ozet = sha256((tuz + parola).encode()).hexdigest()
    hesaplar = f'yonetici:0:0:/ev:{tuz}:{ozet}\n'.encode()
    veri_yukle(w, veri, {'ayarlar': {'sistem.cfg': b'ekran=1280x800\n'},
                        'sistem': {'kullanicilar': hesaplar},
                        '': {'masaustu.elf': elf.read_bytes()}})
    acilis = {**ACILIS, 'ag_aygitlari': ('-nic', 'none')}
    with boot(w, nvme, nvme, sata, **acilis) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        ilk = c.output()
        assert b'GIRIS HAZIR\n' in ilk
        uygulama_hucre(c, 64, 40, 'KEMGU Yerel Oturum', on=gorunum139.BEYAZ, arka=gorunum139.PNC_ODAK)
        screendump(q.f, ornek, q.response)
        for aday in ('hatali491', parola):
            n = len(c.output())
            c.input('yonetici')
            bekle('yerel parola istemi', c.output,
                  lambda s: b'PAROLA\nOKU HAZIR\n' in s[n:], surec=p)
            uygulama_hucre(c, 64, 68, 'Parola (gizli)', on=gorunum139.BEYAZ, arka=gorunum139.IC)
            from uefi_kabuk_kahin import keys
            for harf in aday:
                tus, shift = keys(harf)
                c.vurus(tus, 'shift' if shift else None)
            t0 = perf_counter()
            c.vurus('ret')
            hedef = b'GIRIS yonetici\n' if aday == parola else b'giris basarisiz'
            # Bir sonraki komutun başlangıcını istemin ortasından alma.
            bekle('yerel giriş sonucu ve istem', c.output,
                  lambda s: hedef in s[n:] and s.endswith(b'KABUK_HAZIR\n'), surec=p)
            if aday != parola:
                assert perf_counter() - t0 >= 0.45
                uygulama_hucre(c, 64, 40, 'KEMGU Yerel Oturum', on=gorunum139.BEYAZ, arka=gorunum139.PNC_ODAK)
            assert aday.encode() not in c.output()
        konum = baslat(c)
        tus_vur(c, 'l', 'meta_l')
        uygulama_hucre(c, 32, 32, 'Masaüstü kilitli', arka=gorunum139.PASIF)
        c.input(parola)
        uygulama_hucre(c, *gorunum139.hucre(), '> ')
        kapat(c, konum)
        c.shutdown()
    assert Fat(veri.read()).get('/SISTEM/kullanicilar') == hesaplar
    assert parola.encode() not in veri.read()
    print('Yerel oturum OK: parola gizli, yanlış deneme gecikti, tuzlu özet değişmedi', flush=True)


def cop_yas_kos(w, nvme, sata, veri, elf, ornek):
    from calendar import timegm

    veri_yukle(w, veri, {'ayarlar': {'sistem.cfg': b'ekran=1280x800\n'},
                        '': {'masaustu.elf': elf.read_bytes()}})
    acilis = {**ACILIS, 'ag_aygitlari': ('-nic', 'none')}
    simdi = timegm(RTC.utctimetuple())
    tarihler = {'eski': simdi - 31 * 86400, 'yeni': simdi - 29 * 86400,
                'gelecek': simdi + 86400, 'bozuk': 'gecersiz', 'tarihsiz': None}
    with boot(w, nvme, nvme, sata, **acilis) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        komut(c, 'mkdir /ev/.cop')
        for ad, tarih in tarihler.items():
            yuva = f'/ev/.cop/{ad}'
            komut(c, f'mkdir {yuva}')
            komut(c, f'yaz {yuva}/yer /ev/{ad}.txt')
            komut(c, f'yaz {yuva}/veri icerik-{ad}')
            if tarih is not None:
                komut(c, f'yaz {yuva}/atildi {tarih}')
        konum = baslat(c)
        tus_vur(c, 'f1', 'alt')
        tus_vur(c, 'down')
        tus_vur(c, 'ret')
        uygulama_hucre(c, *gorunum139.baslik(2), 'Dosyalar', arka=gorunum139.ODAK)
        tus_vur(c, 'f7')
        uygulama_hucre(c, *gorunum139.dosya(satir=0), 'Çöp kutusu', arka=gorunum139.ALT)
        uygulama_hucre(c, *gorunum139.dosya(), 'tarihsiz.txt', satirlar=10)
        screendump(q.f, ornek, q.response)
        kapat(c, konum)
        c.shutdown()
    fat = Fat(veri.read())
    assert set(p.casefold() for p in fat.get('/.cop')) >= {'yeni', 'gelecek', 'bozuk', 'tarihsiz'}
    assert 'eski' not in {p.casefold() for p in fat.get('/.cop')}
    for ad in ('yeni', 'gelecek', 'bozuk', 'tarihsiz'):
        assert fat.get(f'/.cop/{ad}/veri') == f'icerik-{ad}'.encode()
    print('Çöp RTC OK: 31 günlük öğe silindi; yeni, gelecekteki, bozuk ve tarihsiz kayıtlar saklandı', flush=True)


def zip_yaz_kos(w, nvme, sata, veri, elf, ornek):
    from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile

    veri0 = b"\xa7ab\x00z" * 6700
    veri1 = b"\xff"
    veri_yukle(w, veri, {'ayarlar': {'sistem.cfg': b'ekran=1280x800\n'},
                        '': {'masaustu.elf': elf.read_bytes()},
                        'arsiv': {'kaynak.bin': veri0, 'kisa.bin': veri1,
                                  'buyuk.bin': bytes(65537)}})
    acilis = {**ACILIS, 'ag_aygitlari': ('-nic', 'none')}
    with boot(w, nvme, nvme, sata, **acilis) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        konum = baslat(c)
        tus_vur(c, 'f1', 'alt')
        tus_vur(c, 'down')
        tus_vur(c, 'ret')
        uygulama_hucre(c, *gorunum139.baslik(2), 'Dosyalar', arka=gorunum139.ODAK)

        def sec(ad, *, on=gorunum139.ON):
            y, _ = uygulama_hucre(c, *gorunum139.dosya(), ad, on=on, satirlar=10)
            tikla(c, gorunum139.dosya()[0]+12, y + 8)

        sec('ARSIV/', on=gorunum139.DIZIN)
        tus_vur(c, 'ret')
        sec('kaynak.bin')
        tus_vur(c, 'f11')
        uygulama_hucre(c, *gorunum139.yalin(3, baslik=True), 'Arşiv yöneticisi', arka=gorunum139.PNC_ODAK)
        uygulama_hucre(c, *gorunum139.yalin(3, satir=1), 'kaynak.bin', arka=gorunum139.PANEL)
        screendump(q.f, ornek, q.response)
        tikla(c, 645, 91)
        sec('kaynak.bin')
        tus_vur(c, 'f11')
        uygulama_hucre(c, *gorunum139.kutu(1280, 800), 'Hedef zaten var', arka=gorunum139.HATA, on=gorunum139.HATA_ON)
        tus_vur(c, 'esc')
        sec('kisa.bin')
        tus_vur(c, 'f11')
        uygulama_hucre(c, *gorunum139.yalin(3, baslik=True), 'Arşiv yöneticisi', arka=gorunum139.PNC_ODAK)
        uygulama_hucre(c, *gorunum139.yalin(3, satir=1), 'kisa.bin', arka=gorunum139.PANEL)
        tikla(c, 645, 91)
        sec('buyuk.bin')
        tus_vur(c, 'f11')
        uygulama_hucre(c, *gorunum139.kutu(1280, 800), 'Dosya okunamadı', arka=gorunum139.HATA, on=gorunum139.HATA_ON)
        tus_vur(c, 'esc')
        sec('kaynak.bin.zip')
        tus_vur(c, 'ret')
        uygulama_hucre(c, *gorunum139.yalin(3, baslik=True), 'Arşiv yöneticisi', arka=gorunum139.PNC_ODAK)
        uygulama_hucre(c, *gorunum139.yalin(3, satir=1), 'kaynak.bin', arka=gorunum139.PANEL)
        screendump(q.f, ornek, q.response)
        tikla(c, 645, 91)
        kapat(c, konum)
        c.shutdown()
    fat = Fat(veri.read())
    assert fat.get('/ARSIV/kaynak.bin') == veri0
    assert 'buyuk.bin.zip' not in fat.get('/ARSIV')
    with ZipFile(BytesIO(fat.get('/ARSIV/kaynak.bin.zip'))) as z:
        assert z.namelist() == ['kaynak.bin'] and z.testzip() is None
        bilgi = z.getinfo('kaynak.bin')
        assert bilgi.compress_type == ZIP_DEFLATED and bilgi.compress_size < len(veri0)
        assert z.read('kaynak.bin') == veri0
    with ZipFile(BytesIO(fat.get('/ARSIV/kisa.bin.zip'))) as z:
        assert z.namelist() == ['kisa.bin'] and z.testzip() is None
        assert z.getinfo('kisa.bin').compress_type == ZIP_STORED
        assert z.read('kisa.bin') == veri1
    print('ZIP yazma OK: Deflate ve Store baytları, CRC, boyut sınırı, üzerine yazma koruması', flush=True)


def main():
    from dalga48_duzenle import buyuk_kos, profil_kaynagi, renk_kos

    senaryolar = {
        'esp-kopya': esp_kopya_kos, 'ayarlar': ayar_kos, 'oturum': oturum_kos, 'cop': cop_kos, 'gop': gop_kos,
        'galeri': galeri_kos, 'arama': arama_kos, 'etkiler': etkiler_kos,
        'kisayol': kisayol_kos, 'kilit': kilit_kos, 'klavye': klavye_kos, 'tekrar': tekrar_kos,
        'secim': secim_kos, 'gri-yazi': yazi_kos, 'arayuz': arayuz_kos, 'sanal-masa': sanal_masa_kos,
        'duzenle-d48': duzenle_kos,
        'duzenle-kapanis-d48': duzenle_kapanis_kos,
        'duzenle-buyuk-d48': buyuk_kos,
        'duzenle-renk-d48': renk_kos,
        'doseme': doseme_kos, 'pencere-gecisi': pencere_gecisi_kos, 'takvim-not': takvim_not_kos,
        'saat-alarm': saat_alarm_kos, 'muzik': muzik_kos, 'goruntu-alma': goruntu_alma_kos,
        'bildirim-paneli-d48': bildirim_paneli_kos,
        'ayar-efi-d49': ayar_efi_kos,
        'ag-ayar-d50': ag_ayar_kos,
        'ag-durum-d50': ag_durum_kos,
        'yerel-giris-d49': yerel_giris_kos,
        'cop-yas-d49': cop_yas_kos,
        'zip-yaz-d49': zip_yaz_kos,
        'arsiv-d49': arsiv_kos,
        'arama-d49': arama_d49_kos,
        'pano-gecmis': pano_gecmis_kos, 'masa-yardim': masa_yardim_kos, 'olcekli-profil': olcekli_profil_kos,
        'bilimsel-hesap': bilimsel_hesap_kos,
        'notlar-markdown': notlar_markdown_kos,
        'simge-dose': simge_dose_kos,
        'otomatik-tema': otomatik_tema_kos,
    }
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('calisma', type=Path)
    p.add_argument('derleyici')
    p.add_argument('--kaynak', type=Path, required=True)
    p.add_argument('--ornek', type=Path, required=True)
    p.add_argument('--senaryo', choices=senaryolar, required=True)
    a = p.parse_args()
    w = a.calisma.resolve()
    cekirdek_derle(w, a.derleyici, CEKIRDEK)
    elf = w / 'masaustu.elf'
    kaynak = a.kaynak
    if a.senaryo == 'olcekli-profil':
        from dalga43_profil import olcum_kaynagi
        kaynak = olcum_kaynagi(kaynak, w, sabit_cpu=True)
    temel = os.environ.get('DALGA48_DUZENLE_TEMEL_ELFLER') if a.senaryo == 'duzenle-buyuk-d48' else None
    if temel:
        elf.write_bytes((Path(temel) / (Path(a.derleyici).name + '.elf')).read_bytes())
    else:
        if a.senaryo == 'duzenle-buyuk-d48':
            kaynak = profil_kaynagi(kaynak, w)
        derle(a.derleyici, kaynak, elf)
    if a.senaryo == 'notlar-markdown':
        notlar = Path(os.environ.get('DALGA45_NOTLAR_KAYNAK', 'test/kullanici/notlar.kem'))
        derle(a.derleyici, notlar, w/'notlar.elf')
    if a.senaryo == 'ag-ayar-d50':
        derle(a.derleyici, Path('test/kullanici/ping.kem'), w/'ping.elf')
    if a.senaryo == 'gop':
        from dalga12_imaj import DATA, ESP, FAT_LEN, gpt
        from dalga41_kur_qemu import SISTEM, YEDEK

        # EFI ekran tercihini yalnız aynı kurulumun 4. bölümünden okur.
        esp, kaynak = usb_hazirla(w, {})
        bos = imaj(w, 'bos.img', FAT_LEN)
        nvme, _, _, veri = gpt(w / 'gop.img', [(esp.disk, esp.start, ESP),
            (bos.disk, 0, SISTEM), (bos.disk, 0, YEDEK),
            (kaynak.disk, kaynak.start, DATA)], kurulu_gpt=True)
        kurulu_esp(nvme)
    elif a.senaryo in ('ayar-efi-d49', 'ag-ayar-d50'):
        nvme, veri = usb_hazirla(w, {})
        kurulu_esp(nvme)
    else:
        nvme, veri = kurulu_imaj(w)
    sata = imaj(w, 'kucuk.img', 32 * 2048)
    senaryolar[a.senaryo](w, nvme, sata, veri, elf, a.ornek)


if __name__ == '__main__':
    main()
