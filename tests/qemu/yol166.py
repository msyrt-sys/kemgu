"""Aynı işlemi iki girişle çalıştır, ızgara hücrelerini ve FAT baytlarını karşılaştır."""
import argparse
import socket
from pathlib import Path
import zlib

import gorunum139 as g
from bekle import bekle
from calisma_dizini import calisma_dizini
from dalga12_fat import Fat
from dalga12_kahin import boot
from dalga41_kur_qemu import acilis_konsolu, imaj, veri_yukle
from dalga42_masaustu_kahin import seri_komut, uygulama_hucre as hucre
from dalga43_masaustu import ACILIS, ayar_dosyasi, baslat, kapat, tikla, surukle as tasi
from dalga43_surec import CEKIRDEK, cekirdek_derle
from duzenle_kahin import yaz
from surec_elf import derle
from surec_imaj import imajlar, kurulu_imaj

BOY = 1280, 800
SABLON = 'işlev main() -> tam32 {\n    ver 0;\n}\n'.encode()


def ac(c, ad='Düzenle'):
    c.vurus('f1', 'alt')
    c.vurus('ret')
    hucre(c, *g.baslik(2), ad, arka=g.ODAK)


def kaydet_tusu(c, arac, no=2):
    if arac:
        x, y = g.istem(no)
        tikla(c, x+16, y+8)
    else:
        c.vurus('s', 'ctrl')


def kaydet(c, ad, arac=False):
    kaydet_tusu(c, arac)
    if ad:
        c.input(ad)
    hucre(c, *g.durum(), 'Kaydedildi', arka=g.ALT)


def sablon(c, diger):
    ac(c)
    if diger:
        c.vurus('n', 'ctrl', 'shift')
        hucre(c, *g.durum(), 'Yeni KEMGU dosyası', arka=g.ALT)
    else:
        # Aynı UTF-8 metnini dosyadan aç.
        c.vurus('f4', 'alt')
        c.vurus('d', 'alt')
        hucre(c, *g.baslik(2), 'Dosyalar', arka=g.ODAK)
        dosya_sec(c, 2, 'ornek.txt')
        c.vurus('ret')
        hucre(c, *g.baslik(3), 'Düzenle', arka=g.ODAK)
    no = 2 if diger else 3
    hucre(c, *g.belge(no, 1), 'şlev main() -> tam32 {')
    hucre(c, *g.belge(no, 0, 1), '    ver 0;')
    c.vurus('s', 'ctrl', 'shift')
    c.input('son.txt')
    hucre(c, *g.durum(no), 'Kaydedildi', arka=g.ALT)
    c.vurus('esc')


def kapanis(c, yol):
    ac(c)
    yaz(c, 'koru')
    hucre(c, *g.belge(2), 'koru')
    tikla(c, *g.baslik())
    hucre(c, *g.baslik(), 'Terminal 1', arka=g.ODAK)
    cik(c, yol)
    hucre(c, *g.kutu(*BOY), 'Kaydetmeden kapat? E/H', arka=g.BOLME, on=g.BEYAZ)
    c.vurus('h')
    hucre(c, *g.belge(2), 'koru')
    kaydet(c, 'son.txt', arac=bool(yol))
    tikla(c, *g.baslik())
    hucre(c, *g.baslik(), 'Terminal 1', arka=g.ODAK)
    cik(c, yol if yol == 1 else 0)


def cik(c, yol):
    if yol == 1:
        c.input('masaustu kapat')
    elif yol == 2:
        c.vurus('f1', 'alt', 'shift')
        c.vurus('down')
        c.vurus('ret')
    else:
        c.vurus('esc')


def yeniden(c, diger):
    kapanis(c, 2 if diger else 0)


def klavye(c, diger):
    ac(c, 'Ayarlar')
    if diger:
        c.vurus('f1')
    c.vurus('spc', 'ctrl', 'alt')
    hucre(c, *g.cubuk_klavye(*BOY), 'US', on=g.IPUCU, arka=g.ALT)
    if diger:
        c.vurus('f1')
    hucre(c, *g.ayar(2, 3, deger=True), 'US')
    c.vurus('esc')


def kisalt(c, arac):
    # Hatasız akışta da eski dosyanın sonu kalmamalı.
    ac(c)
    yaz(c, 'korux')
    kaydet(c, 'son.txt')
    c.vurus('backspace')
    hucre(c, *g.belge(2), 'koru')
    kaydet(c, None, arac)
    c.vurus('esc')


def dolu(c, arac):
    ac(c)
    yaz(c, 'koru')
    kaydet(c, 'son.txt')
    yaz(c, 'x')
    kaydet_tusu(c, arac)
    dolu_onay(c, 2)
    hucre(c, *g.belge(2), 'korux')
    c.vurus('s', 'ctrl', 'shift')
    c.input('yedek.txt')
    hucre(c, *g.durum(), 'Kaydedildi', arka=g.ALT)
    c.vurus('esc')


def dolu_onay(c, no):
    for ikinci, metin in enumerate(('Belge kaydedilemedi.', 'Yer açıp Ctrl+S ile kaydedin')):
        hucre(c, *g.kutu(*BOY, no, aciklama=ikinci), metin, on=g.HATA_ON, arka=g.HATA)
    c.vurus('ret')
    c.vurus('f4', 'alt')
    hucre(c, *g.kutu(*BOY, no), 'Kaydetmeden kapat? E/H', arka=g.BOLME, on=g.BEYAZ)
    c.vurus('h')


def kapasite(c, arac):
    c.vurus('d', 'alt')
    hucre(c, *g.baslik(2), 'Dosyalar', arka=g.ODAK)
    dosya_sec(c, 2, 'dolu.txt')
    c.vurus('ret')
    hucre(c, *g.belge(3, 1), 'oru')
    yaz(c, 'x')
    kaydet_tusu(c, arac, 3)
    dolu_onay(c, 3)
    hucre(c, *g.belge(3), 'x')
    hucre(c, *g.belge(3, 2), 'oru')
    c.vurus('f4', 'alt')
    hucre(c, *g.kutu(*BOY, 3), 'Kaydetmeden kapat? E/H', arka=g.BOLME, on=g.BEYAZ)
    c.vurus('e')
    hucre(c, *g.baslik(2), 'Dosyalar', arka=g.ODAK)
    c.vurus('esc')


def dosya_sec(c, no, ad):
    x, y = g.dosya(no)
    satir, _ = hucre(c, x, y, ad, satirlar=16)
    tikla(c, x+8, satir+8)


def eksik(c, panel):
    # İki pencereden biri eski yolu tutarken diğerinde dosyayı taşı.
    ac(c)
    yaz(c, 'koru')
    kaydet(c, 'eski.txt')
    c.vurus('f4', 'alt')
    for no in (2, 3):
        c.vurus('d', 'alt')
        hucre(c, *g.baslik(no), 'Dosyalar', arka=g.ODAK)
        dosya_sec(c, no, 'eski.txt')
    c.vurus('f6')
    c.input('son.txt')
    hucre(c, *g.durum(3), 'İşlem tamamlandı', arka=g.ALT)
    c.vurus('f4', 'alt')
    hucre(c, *g.baslik(2), 'Dosyalar', arka=g.ODAK)
    if panel:
        c.vurus('o', 'ctrl', 'shift')
        hucre(c, *g.panel_satir(2), 'Son kullanılan dosyalar', arka=g.PASIF)
        c.vurus('ret')
        hucre(c, *g.panel_satir(9), 'Belge açılamadı', arka=g.PASIF)
        c.vurus('esc')
    else:
        c.vurus('ret')
        hucre(c, *g.kutu(*BOY, 3), 'Belge açılamadı', on=g.HATA_ON, arka=g.HATA)
        c.vurus('ret')
    c.vurus('esc')


def kopya(kok, kaynak):
    # Önce aç, sonra ilk veri yazımına ENOSPC döndür. FAT üzerinde gerçek
    # açma, kapatma ve yeniden okuma eski belgenin kesilip kesilmediğini ölçer.
    s = kaynak.read_text(encoding='utf-8')
    satir = 'r=kag_hepsini_yaz(fd,is,n olarak tam64);'
    assert s.count(satir) == 1
    yeni = '''eğer b.t.boy==5 ve kag_esit(b.yol,"/ev/son.txt") { r= -28; }
        değilse { '''+satir+' }'
    p = kok/'masaustu.kem'
    p.write_text(s.replace(satir, yeni), encoding='utf-8', newline='')
    return p


def birak(c, surukle, buyuk=False):
    ad = 'sinir.txt' if buyuk else 'ornek.txt'
    if surukle:
        ac(c)
        if not buyuk:
            c.vurus('i', 'ctrl')
            hucre(c, *g.durum(), 'Harfe duyarlı', arka=g.ALT)
            c.vurus('f', 'ctrl')
            yaz(c, 'eski')
        x, y = g.baslik(2)
        dx = 320
        tasi(c, x+40, y+4, x+40+dx, y+4)
        c.vurus('d', 'alt')
        hucre(c, *g.baslik(3), 'Dosyalar', arka=g.ODAK)
        fx, fy = g.dosya(3)
        satir, _ = hucre(c, fx, fy, ad, satirlar=16)
        x, y = g.belge(2)
        tasi(c, fx+8, satir+8, x+dx+480, y+8)
        no = 2
    else:
        c.vurus('d', 'alt')
        hucre(c, *g.baslik(2), 'Dosyalar', arka=g.ODAK)
        dosya_sec(c, 2, ad)
        c.vurus('ret')
        no, dx = 3, 0
    if buyuk:
        x, y = g.kutu(*BOY, no)
        hucre(c, x+dx, y, 'Belge çok büyük', on=g.HATA_ON, arka=g.HATA)
        c.vurus('ret')
    else:
        x, y = g.belge(no, 1)
        hucre(c, x+dx, y, 'şlev main() -> tam32 {')
        if not surukle:
            c.vurus('i', 'ctrl')
        c.vurus('i', 'ctrl')
        x, y = g.durum(no)
        hucre(c, x+dx, y, 'Harfe duyarsız', arka=g.ALT)
        c.vurus('s', 'ctrl', 'shift')
        c.input('son.txt')
        hucre(c, x+dx, y, 'Kaydedildi', arka=g.ALT)
    c.vurus('esc')


def sinir(c, surukle):
    birak(c, surukle, buyuk=True)


def seri(w, elf, dis):
    usb, nvme, sata = imajlar(w, {}, masaustu=elf.read_bytes(),
                              masa_menu=b'duzenle\nterminal\nkapat\n')
    with boot(w, usb[0], nvme, sata, klavye='ps2', gop_coz=BOY, seri_baglanti=True,
              ag_aygitlari=('-nic', 'none')) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        hucre(c, *g.hucre(), '> ')
        ac(c)
        yaz(c, 'koru')
        hucre(c, *g.belge(2), 'koru')
        if dis:
            with socket.socket(socket.AF_UNIX) as soket:
                soket.connect(str(w/'dalga12-uart.sock'))
                seri_komut(c, soket, 'masaustu kapat', b'KABUK_HAZIR')
        else:
            c.vurus('esc')
        hucre(c, *g.kutu(*BOY), 'Kaydetmeden kapat? E/H', arka=g.BOLME, on=g.BEYAZ)
        c.vurus('h')
        hucre(c, *g.belge(2), 'koru')
        kaydet(c, '/ev/son.txt')
        c.vurus('esc')
        bekle('Kabuğa dönüş', c.output, lambda b: b'cikis=0]' in b, surec=p)
        q.call('quit')
        assert p.wait(timeout=5) == 0
    fat = Fat(usb[1].read())
    fat.verify_info()
    assert fat.get('/son.txt') == b'koru'
    return fat.get('/son.txt')


def dene(w, elf, islem, yol):
    if islem == seri:
        return seri(w, elf, yol)
    nvme, veri = kurulu_imaj(w)
    dosyalar = {'masaustu.elf': elf.read_bytes(), 'ornek.txt': SABLON}
    if islem == sinir:
        dosyalar['sinir.txt'] = b'z'*(4*1024*1024+1)
    sata = imaj(w, 'kucuk.img', 32 * 2048)
    menu = b'ayarlar' if islem == klavye else b'duzenle'
    dizinler = {'ayarlar': {'sistem.cfg': b'ekran=1280x800\n',
                            'menu': menu+b'\nterminal\ndosyalar\nkapat\n'}, '': dosyalar}
    if islem == kapasite:
        # Eski içerik 32 küme. Yeni sürüm için yalnız 16 küme kalsın.
        dosyalar['dolu.txt'] = b'koru\n'+b'a'*(16384-5)
        veri_yukle(w, veri, dizinler)
        fat = Fat(veri.read())
        fat.verify_info()
        assert fat.spc == 1
        i = fat.info*512+488
        bos = int.from_bytes(fat.data[i:i+4], 'little')
        dizinler['ayarlar']['dolgu.bin'] = bytes((bos-16)*512)
    veri_yukle(w, veri, dizinler)
    if islem == kapasite:
        assert int.from_bytes(veri.read()[i:i+4], 'little') == 16
    with boot(w, nvme, nvme, sata, **{**ACILIS, 'ag_aygitlari': ('-nic', 'none')}) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        konum = baslat(c)
        islem(c, yol)
        kapat(c, konum, esc=False)
        if islem == kapasite:
            # Kapanış günlüğünün de yer bulamadığını seri hattan doğrula.
            c.expected += b'UYARI kapanis kaydi disk dolu\n'
        c.shutdown()
    fat = Fat(veri.read())
    fat.verify_info()
    assert fat.get('/ornek.txt') == SABLON
    if islem == kapasite:
        assert fat.get('/dolu.txt') == dosyalar['dolu.txt']
        return fat.get('/dolu.txt')
    if islem == sinir:
        assert fat.get('/sinir.txt') == dosyalar['sinir.txt']
        return fat.get('/sinir.txt')
    if islem == klavye:
        ayar = ayar_dosyasi(fat, 'sistem.cfg')
        assert b'klavye=us\n' in ayar, ayar
        return ayar
    if islem == dolu:
        assert fat.get('/yedek.txt') == b'korux'
    son = fat.get('/son.txt')
    assert son == (SABLON if islem in (sablon, birak) else b'koru'), son
    if islem in (kapanis, yeniden):
        kayit = ayar_dosyasi(fat, 'masa.dat')
        assert kayit[:8] == b'KEMMAS43' and int.from_bytes(kayit[-8:], 'little') == zlib.crc32(kayit[:-8])
        return son, kayit
    return son


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--kaynak', type=Path, default=Path('test/kullanici/masaustu.kem'))
    p.add_argument('senaryo', nargs='*')
    a = p.parse_args()
    with calisma_dizini(prefix='y166-') as tmp:
        kok = Path(tmp)
        elf = kok / 'masaustu.elf'
        derle('build/codegen', a.kaynak, elf)
        ciftler = (sablon, kapanis, klavye, yeniden, eksik, dolu, birak, sinir, seri, kapasite, kisalt)
        isler = {f.__name__: f for f in ciftler}
        for ad in a.senaryo or isler:
            islem = isler[ad]
            konuk = elf
            if islem == dolu:
                konuk = kok/'dolu.elf'
                derle('build/codegen', kopya(kok, a.kaynak), konuk)
            for i in range(2):
                print('YOL166', ad, i, flush=True)
                w = kok / (ad+str(i))
                w.mkdir()
                cekirdek_derle(w, 'build/codegen', CEKIRDEK)
                sonuc = dene(w, konuk, islem, i)
                if i == 0:
                    ilk = sonuc
                else:
                    assert sonuc == ilk, ad
            print('YOL166 OK', ad, flush=True)
