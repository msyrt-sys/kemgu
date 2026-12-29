"""İki kurulu diskte aynı olayları PSF hücreleri ve FAT baytlarıyla doğrula."""
import gorunum139
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic
import argparse
import struct

from arm_kabuk_parite import ISTEM
from arm_ramfb_kahin import kabuk_ac
from bekle import BeklemeAsimi
from dalga41_kur_qemu import komut
from dalga43_arm import EK, veri_fat
from dalga43_masaustu import baslat, kapat, tikla, surukle
from masa100 import (ACILIS, ALT, BOZUK, CEKIRDEK, Fat, KAYNAK, ODAK, PNG, TR,
                     acilis_konsolu, boot, cekirdek_derle, derle, hucre, imaj, jpeg,
                     kurulu_imaj, piksel_alani, resim, veri_yukle)
from oturum104 import Tablet, disk_kur, yonetici_giris
from smp_kahin import bellek, sayac
from yas115 import bellek_bekle

UYG = {0: 'Terminal 2', 1: 'Dosyalar', 2: 'Düzenle', 3: 'Görüntüleyici',
       4: 'Ayarlar', 6: 'Görev yöneticisi'}
GEN = {i: gorunum139.pencere(1280, 800, 2)[3] for i in UYG}


def menu(c, sira, once, fare):
    if fare:
        dokun(c, 40, 787)
        dokun(c, 45, 463+26*sira)
    else:
        c.vurus('f1', 'alt')
        for _ in range(abs(sira-once)):
            c.vurus('down' if sira > once else 'up')
        c.vurus('ret')


def dokun(c, *xy):
    if isinstance(c, Tablet):
        c.tikla(*xy)
    else:
        tikla(c, *xy)


def odak(c, n, x=None, y=None):
    _, sol, ust, _, _ = gorunum139.pencere(1280, 800, n)
    x = sol if x is None else x
    y = ust if y is None else y
    hucre(c, x+8, y+8, f'Terminal {n}', arka=ODAK)


def ac_kapat(c, boz):
    once = 0
    for fare in (False, True):
        for i in (*UYG, 0):
            menu(c, i, once, fare)
            once = i
            # Odaksız başlık, yeni yuva gerçekten açılmadan hatayı kabul etmemeyi sağlar.
            hucre(c, *gorunum139.baslik(), 'T', arka=gorunum139.PASIF)
            try:
                hucre(c, *gorunum139.baslik(2), UYG[i], arka=ODAK, sure=1 if boz else 15)
            except BeklemeAsimi:
                if not boz:
                    raise
                hucre(c, *gorunum139.baslik(2), ' '*len(UYG[i]), arka=ODAK)
            else:
                assert not boz, ('Çizim sabotajı sessiz', i)
            if fare:
                dokun(c, 112+GEN[i]-12, 108)
            else:
                c.vurus('f4', 'alt')
            odak(c, 1)
            print('KIRMIZI' if boz else 'OK', 'fare' if fare else 'klavye', UYG[i])


def sec(c, ad, dizin=False):
    renk = gorunum139.DIZIN if dizin else gorunum139.ON
    y, _ = hucre(c, *gorunum139.dosya(), ad, satirlar=6, on=renk)
    for _ in range(1+(y-176)//16):
        c.vurus('down')
    hucre(c, 280, y, ad, arka=gorunum139.SECIM, on=gorunum139.BEYAZ)


def ac(c, ad, dizin=False):
    sec(c, ad, dizin)
    c.vurus('ret')


def dosya(c):
    menu(c, 1, 0, False)
    ac(c, 'IS/', True)
    sec(c, 'asli.bin')
    for tus, ad in [('f5', 'ara.bin'), ('f6', 'son.bin')]:
        c.vurus(tus)
        c.input(ad)
        hucre(c, *gorunum139.durum(), 'İşlem tamamlandı', arka=ALT)
        sec(c, ad)
    c.vurus('delete')
    hucre(c, *gorunum139.kutu(1280, 800), 'Çöpe taşınsın mı? E/H', arka=gorunum139.BOLME, on=gorunum139.BEYAZ)
    c.vurus('e')
    hucre(c, *gorunum139.durum(), 'Çöpe taşındı', arka=ALT)
    c.vurus('f7')
    sec(c, 'son.bin')
    c.vurus('f8')
    hucre(c, *gorunum139.durum(), 'Geri alındı', arka=ALT)
    c.vurus('f7')
    hucre(c, *gorunum139.dosya(), 'son.bin', satirlar=6)
    print('Kopyala, taşı, çöp ve geri al OK')
    ac(c, 'not.txt')
    hucre(c, *gorunum139.baslik(3), 'Düzenle', arka=ODAK)
    c.input(TR)
    hucre(c, *gorunum139.belge(), TR)
    c.vurus('s', 'ctrl')
    hucre(c, *gorunum139.durum(3), 'Kaydedildi', arka=ALT)
    c.vurus('f4', 'alt')
    hucre(c, *gorunum139.baslik(2), 'Dosyalar', arka=ODAK)
    c.vurus('ret')
    hucre(c, *gorunum139.belge(3, 1), TR[1:])
    c.vurus('f4', 'alt')
    hucre(c, *gorunum139.baslik(2), 'Dosyalar', arka=ODAK)
    print('UTF-8 yeniden aç OK')
    resim(c, ac)


def pencereler(c, fare):
    for i in range(2, 19):
        menu(c, 0, 0, fare)
        odak(c, i)
    for i in range(18, 1, -1):
        if fare:
            dokun(c, 96+16*(i-1)+788, 64+32*((i-1)%6)+12)
        else:
            c.vurus('f4', 'alt')
        odak(c, i-1)
    print('18 pencere', 'fare' if fare else 'klavye', 'OK')
    menu(c, 0, 0, fare)
    odak(c, 2)
    if fare:
        git = c.surukle if isinstance(c, Tablet) else lambda *a: surukle(c, *a)
        git(148, 106, 24, 182)
        odak(c, 2, 0, 172)
        git(36, 182, 1279, 330)
    else:
        for _ in range(15):
            c.vurus('left', 'alt')
        odak(c, 2, 0, 96)
        c.vurus('right', 'meta_l')
    odak(c, 2, 640, 0)
    if fare:
        dokun(c, 1248, 12)
    else:
        c.vurus('tab')
        c.vurus('ret')
    odak(c, 1)
    if fare:
        dokun(c, 320, 788)
    else:
        c.vurus('tab', 'alt')
    odak(c, 2, 640, 0)
    if fare:
        dokun(c, 1268, 12)
    else:
        c.vurus('f4', 'alt')
    odak(c, 1)
    if fare:
        dokun(c, 884, 76)
    else:
        c.vurus('f4', 'alt')
    def duvar(x, y):
        adim = (68+y)//24
        return bytes((16, 30+adim, 48+adim))
    piksel_alani(c, 156, 68, 120, 16, duvar, 'Son pencereden sonra duvar')
    menu(c, 0, 0, fare)
    odak(c, 1)


def arm_kaynak(c):
    # python3 -c 'print(20*8,6*8,2*8)' → KAP_BOY, AFD_YUVA, açık alanı.
    # AEL tablosundaki her ELF bir süreç kaydı ve hemen ardından
    # 16 adet 48 baytlık tanıtıcı taşır. 0..2 standart akışlardır.
    q = c.q
    q.call('stop')
    try:
        tablo = sayac(q, c.w, c.sim['ael_isler'])
        kayitlar = struct.unpack('<8Q', bellek(q, c.w, tablo, 64)) if tablo else ()
        fd = soket = 0
        for r in filter(None, kayitlar):
            pid = sayac(q, c.w, r+64)
            t = bellek(q, c.w, r+160, 8+48*16)
            assert pid and struct.unpack_from('<Q', t)[0] == pid
            for i in range(3, 16):
                acik, tur = struct.unpack_from('<Qq', t, 16+48*i)
                assert acik in (0, 1)
                fd += acik
                soket += acik and tur in (-5, -6, -7)
        return sum(bool(r) for r in kayitlar), fd, soket
    finally:
        q.call('cont')


def isler(c, boz, ikinci):
    if ikinci:
        hucre(c, *gorunum139.ayar(2, 1, deger=True), 'Karşıt  F3', on=gorunum139.BEYAZ, arka=0)
        return
    odak(c, 1)
    if isinstance(c, Tablet):
        once = arm_kaynak(c)
        assert once == (1, 0, 0), once
    ac_kapat(c, boz)
    if boz:
        return
    c.input('echo '+TR)
    hucre(c, *gorunum139.hucre(satir=1), TR)
    dosya(c)
    menu(c, 6, 1, False)
    from piksel139 import eslesme
    from kosucu.masa120 import liste
    eslesme(c, 120, 192, 192, 16, liste(), 'Süreç sütunları')
    c.vurus('tab', 'alt')
    c.input('calistir /ev/yuk.elf')
    hucre(c, *gorunum139.hucre(satir=1), 'Gorev yuku hazir', satirlar=6)
    c.vurus('tab', 'alt')
    hucre(c, *gorunum139.hucre(2, 19, 4), '/ev/yuk.elf' if isinstance(c, Tablet) else 'yuk.elf')
    # Silme öncesinde önce masaüstünün, sonra yükün seçildiğini doğrula.
    for satir in (3, 4):
        c.vurus('down')
        hucre(c, *gorunum139.hucre(2, 5, satir), '>')
    c.vurus('delete')
    hucre(c, *gorunum139.kutu(1280, 800), 'PID ', arka=gorunum139.BOLME, on=gorunum139.BEYAZ)
    c.vurus('ret')
    hucre(c, *gorunum139.durum(), 'Sonlandırma istendi', arka=ALT)
    hucre(c, *gorunum139.hucre(2, 19, 4), '       ')
    hucre(c, *gorunum139.hucre(2, 11, 1), 'Süreç 1 ')
    c.vurus('f4', 'alt')
    odak(c, 1)
    menu(c, 0, 6, False)
    odak(c, 2)
    c.vurus('f4', 'alt')
    odak(c, 1)
    for fare in (False, True):
        pencereler(c, fare)
    if isinstance(c, Tablet):
        sonra = arm_kaynak(c)
        assert once == sonra, (once, sonra)
    menu(c, 4, 0, False)
    c.vurus('f3')
    hucre(c, *gorunum139.ayar(2, 1, deger=True), 'Karşıt  F3', on=gorunum139.BEYAZ, arka=0)


def kos(w, arm, boz):
    der = 'build/codegen'
    kaynak = Path('test/kullanici/masaustu.kem')
    if boz:
        metin = kaynak.read_text(encoding='utf-8')
        yer = 'eğer y>=bas ve y<bas+16 {'
        assert metin.count(yer) == 1
        kaynak = w/'masaustu.kem'
        kaynak.write_text(metin.replace(yer, yer+'\n        eğer p.kimlik==2 { ver 0; }'), encoding='utf-8')
    for ad, yol in [('masaustu', kaynak), ('yuk', Path('tests/qemu/uygulama/masa170.kem'))]:
        derle(der, yol, w/(ad+'.elf'), arm=arm)
    veri = {'ayarlar': {'sistem.cfg': b'ekran=1280x800\n'},
            'is': {'asli.bin': KAYNAK, 'not.txt': b''},
            'foto': {'a.png': PNG[1], 'b.jpeg': jpeg()[0], 'c.png': BOZUK[1]},
            '': {'yuk.elf': (w/'yuk.elf').read_bytes()}}
    veri.setdefault('bin' if arm else '', {})['masaustu.elf'] = (w/'masaustu.elf').read_bytes()
    if arm:
        img = Path('build/kem_os.img').resolve()
        disk = disk_kur(w, veri, yonetici=True)
    else:
        cekirdek_derle(w, der, CEKIRDEK)
        disk, bolum = kurulu_imaj(w)
        sata = imaj(w, 'kucuk.img', 32*2048)
        veri_yukle(w, bolum, veri)
    for i in range(1 if boz else 2):
        bellek_bekle()
        if arm:
            with kabuk_ac(w/str(i), img, True, disk=disk, ek=(*EK, '-no-reboot')) as (s, q, _):
                c = Tablet(w, s, q, img)
                yonetici_giris(s)
                isler(c, boz, i)
                c.vurus('esc')
                s.bekle(ISTEM)
                s.komut('sonuc', b'0\n')
                assert arm_kaynak(c) == (0, 0, 0)
                assert c.bos() == 3584 and not sayac(q, w, c.sim['ael_dolu'])
        else:
            with boot(w, disk, disk, sata, **{**ACILIS, 'ag_aygitlari': ('-nic', 'none')},
                      gop_coz=(1280, 800)) as (q, p, ser):
                c = acilis_konsolu(w, q, p, ser)
                bos = c.bos_cerceve()
                konum = len(c.output())
                if i:
                    c.input('baslat /ev/masaustu.elf oturum')
                else:
                    baslat(c)
                isler(c, boz, i)
                kapat(c, konum)
                assert c.bos_cerceve() == bos
                assert b'KAYNAK surec fd soket 0 0 0\n' in komut(c, 'sistem durum')
                c.expected = c.output()
                c.shutdown()
    if not boz:
        fat = veri_fat(disk) if arm else Fat(bolum.read())
        fat.verify_info()
        d = {a.lower(): fat.get('/IS/'+a) for a in fat.get('/IS') if a.lower().endswith(('.bin', '.txt'))}
        assert d == {'not.txt': (TR+'\n').encode(), 'asli.bin': KAYNAK, 'son.bin': KAYNAK}, d.keys()
        return d


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--mimari', choices=['arm', 'x86'])
    p.add_argument('--sabotaj', action='store_true')
    a = p.parse_args()
    son = []
    for mimari in ([a.mimari] if a.mimari else ['arm', 'x86']):
        bellek_bekle()
        with TemporaryDirectory(dir='build', prefix='m117-') as d:
            bas = monotonic()
            son.append(kos(Path(d).resolve(), mimari == 'arm', a.sabotaj))
            print(mimari, 'OK', round(monotonic()-bas, 2), 'sn')
    if len(son) == 2:
        assert son[0] == son[1]
