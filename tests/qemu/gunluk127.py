"""İlk kullanım. Belgelenen girdileri iki kurulu QEMU masaüstünde yürüt."""
import gorunum139
import argparse
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory
from time import monotonic

import masa117 as m
from bekle import bekle
from dalga43_masaustu import ayar_dosyasi
from kabul120 import bellek_bekle
from piksel139 import eslesme

from kosucu.masa120 import ciz

from gunluk127_olcum import butce, isaretler, isler
IC = gorunum139.IC
UZUN = 'çiçekli-günün-öyküsü.txt'
ORNEK = 'örnek\n'.encode()
ILK = {'is': {'not.txt': b'eski eski\n', 'ad.txt': ORNEK, 'git.txt': ORNEK, 'sil.txt': ORNEK},
       'foto': {'a.png': m.PNG[1], 'b.png': m.BOZUK[1], 'uzun.txt': b'a'*8189+b'son'},
       'yeni': {}}


def kaynak(w, arm):
    # Ölçüm yalnız yeni ELF'te. Çizim bitişinde gerçek olayın sırasını,
    # çizim sayacını ve konuğun saatini seri hatta gönder.
    s = Path('test/kullanici/masaustu.kem').read_text(encoding='utf-8')
    def ekle(a, b):
        nonlocal s
        assert s.count(a) == 1, a
        s = s.replace(a, b)
    ekle('sabit MASA_PROFIL: mantıksal = yanlış;', 'sabit MASA_PROFIL: mantıksal = doğru;')
    ekle('değişken is: tam64=olay+64+(MASA_EN_GEN olarak tam64)*4;', '''
    değişken sira127: tam64=0;
    değişken alan127: tam64=kag_ayir(32);
    eğer alan127==0 { ver 3; }
    değişken is: tam64=olay+64+(MASA_EN_GEN olarak tam64)*4;''')
    ekle('değişken ham_kod: tam64=sis_alan(olay,1);', '''
        değişken giris127: mantıksal=(tur==1 ve sis_alan(olay,3)==1) veya
            (tur==2 ve (sis_alan(olay,5)&1)!=0 ve değil once_sol);
        değişken ham_kod: tam64=sis_alan(olay,1);''')
    son = 'değilse eğer tur!=0 ve değil masa_menu_ciz(&değişken h,&m,&menu,tur==2 ve değil yenile) { ver 3; }'
    ekle(son, son+'''
        eğer giris127 {
            sira127=sira127+1;
            sis_metin("M127 "); sis_metin(masa_izleme_sayi(sira127,alan127));
            sis_metin(" "); sis_metin(masa_izleme_sayi(sis_tik(),alan127));
            değişken olcu127: tam64=0;
            güvensiz { olcu127=masa_profil_cizim; }
            sis_metin(" "); kag_satir(masa_izleme_sayi(olcu127,alan127));
        }''')
    # Yalnız iki özel hedefte sistem çağrısının red yolunu canlandır.
    fd = 'değişken fd: tam64=sis_ac(b.yol,kip);'
    ekle(fd, '''eğer kag_esit(b.yol,"/ev/yeni/dolu.txt") { ver -28; }
    eğer kag_esit(b.yol,"/salt.txt") { ver -30; }
    '''+fd)
    p = w/'masaustu.kem'
    p.write_text(s, encoding='utf-8')
    return p


def hazirla(w, arm):
    bellek_bekle()
    m.derle('build/codegen', kaynak(w, arm), w/'masaustu.elf', arm=arm)
    bellek_bekle()
    m.derle('build/codegen', Path('tests/qemu/gunluk127_yaz.kem'), w/'yaz.elf', arm=arm)
    veri = {**ILK, 'ayarlar': {'sistem.cfg': b'ekran=1280x800\n'},
            '': {'yaz.elf': (w/'yaz.elf').read_bytes()}}
    veri.setdefault('bin' if arm else '', {})['masaustu.elf'] = (w/'masaustu.elf').read_bytes()
    bellek_bekle()
    if arm:
        disk = m.disk_kur(w, veri, yonetici=True)
        return disk, None, lambda: m.veri_fat(disk)
    m.cekirdek_derle(w, 'build/codegen', m.CEKIRDEK)
    disk, bolum = m.kurulu_imaj(w)
    m.veri_yukle(w, bolum, veri)
    return disk, m.imaj(w, 'sata.img', 32*2048), lambda: m.Fat(bolum.read())


def belgeler(fat):
    d = {}
    for klasor in ILK:
        kok = '/'+klasor.upper()
        for ad in fat.get(kok):
            if ad not in ('.', '..'):
                yol = klasor+'/'+ad.lower()
                assert yol not in d, yol
                d[yol] = fat.get(kok+'/'+ad)
    return d


class Oturum:
    def __init__(self, c, seri, fat):
        self.c, self.seri, self.fat = c, seri, fat
        self.once = self.sira = self.tik = 0
        self.son = ''
        self.cizimler = []
        self.konum = len(seri.read_bytes())
        self.beklenen = {d+'/'+n: b for d, dosyalar in ILK.items() for n, b in dosyalar.items()}
        self.ilk = self.beklenen.copy()
        self.tema = False
        self.terminal_dolu = False

    def hucre(self, x, y, yazi, arka=IC, on=gorunum139.ON, satir=1):
        if self.tema:
            arka = {IC: 0, m.ODAK: 0x0648b0, m.ALT: 0x111111}.get(arka, arka)
            on = 0xffffff
        j, self.son = eslesme(self.c, x, y, len(yazi)*8, 16, ciz(yazi, arka, on), yazi, satir)
        return j

    def resim(self, z):
        px = m.PNG[2]
        rgb = b''.join(px[(y+220*(z-1))*3//(440*z)][(x+392*(z-1))*4//(784*z)]
                       for y in range(440) for x in range(784))
        _, self.son = eslesme(self.c, 136, 192, 784, 440, rgb, f'PNG {z}x')

    def kayit(self, ad):
        assert self.son, ad
        def oku():
            with self.seri.open('rb') as f:
                f.seek(self.konum)
                return f.read()
        veri = bekle('M127 '+ad, oku, lambda b: b.endswith(b'\n') and b'M127 ' in b,
                     sure=8, surec=self.c.p)
        self.sira, self.tik, sureler = isaretler(veri, self.sira, self.tik)
        self.cizimler.extend(sureler)
        self.konum += len(veri)
        dosya = belgeler(self.fat())
        assert dosya == self.beklenen, (ad, {y for y in dosya.keys() | self.beklenen.keys()
                                             if dosya.get(y) != self.beklenen.get(y)})
        print(f'{self.no:02} {ad} M127 {self.sira} ekran={self.son} FAT={len(dosya)}')
        self.son = ''

    def ac(self, no, fare=False, pencere=2):
        m.menu(self.c, no, self.once, fare)
        # Fare satırı doğrudan açar, klavyenin menu.secim değeri değişmez.
        if not fare:
            self.once = no
        ad = m.UYG[no] if no else f'Terminal {pencere}'
        self.hucre(104+16*(pencere-1), 72+32*((pencere-1)%6), ad, m.ODAK)
        self.kayit(ad)

    def kapat(self, adet=1, kirli=False):
        for i in range(adet):
            self.c.vurus('f4', 'alt')
            if not i and kirli:
                self.hucre(336, 326, 'Kaydetmeden kapat? E/H', gorunum139.BOLME, gorunum139.BEYAZ)
                self.kayit('kapatma onayı')
                self.c.vurus('e')
        self.hucre(104, 72, 'Terminal 1', m.ODAK)

    def sec(self, ad, dizin=False):
        renk = gorunum139.DIZIN if dizin else gorunum139.ON
        y = self.hucre(280, 176, ad, on=renk, satir=6)
        for _ in range(1+(y-176)//16):
            self.c.vurus('down')
        self.hucre(280, y, ad, gorunum139.SECIM, gorunum139.BEYAZ)
        self.kayit('seç '+ad)

    def dosya(self, yol):
        dizin, _, ad = yol.removesuffix(' seç').partition('/')
        self.sec(dizin.upper()+'/', True)
        self.c.vurus('ret')
        self.hucre(280, 160, '/ev/'+dizin.upper(), m.ALT)
        self.kayit('aç '+dizin)
        if ad:
            self.sec(ad)
            if not yol.endswith(' seç'):
                self.c.vurus('ret')
                self.hucre(136, 136, 'Görüntüleyici' if ad.endswith('.png') else 'Düzenle', m.ODAK)
                self.kayit('aç '+ad)

    def tus(self, ad, yazi, x=120, y=608, arka=m.ALT, satir=1, on=gorunum139.ON):
        tuslar = {'Ctrl': 'ctrl', 'Alt': 'alt', 'Shift': 'shift', 'Esc': 'esc'}
        *mod, kod = ad.split('+')
        self.c.vurus(kod.lower(), *(tuslar[k] for k in mod))
        self.hucre(x, y, yazi, arka, on, satir)
        self.kayit(ad)

    def metin(self, s, yazi, x=120, y=608, arka=m.ALT, satir=1):
        self.c.input(s)
        # İlk turdan sonra ekran doludur. Eski turdaki aynı ileti,
        # yeni komut bitmeden yanlışlıkla eşleşmesin.
        if x == 104 and self.terminal_dolu:
            self.hucre(104, 544, yazi)
            self.hucre(104, 560, '> ')
        else:
            self.hucre(x, y, yazi, arka, satir=satir)
        self.kayit(s)

    def yaz(self, s):
        self.c.input(s)
        self.hucre(176, 160, s)
        self.kayit(s)

    def is_yap(self, no, adim):
        self.no = no
        c = self.c
        bas, *a = adim
        if bas == 'Dosyalar':
            self.ac(1)
            self.dosya(a.pop(0))
        elif bas == 'Düzenle':
            self.ac(2)
            self.yaz(a.pop(0))
        if no in (1, 5, 8, 21, 25, 26, 27):
            x, y = (136, 640) if no == 8 else (120, 608)
            self.tus(a[0], 'Kaydet:', x, y-472)
            if no == 1:
                self.beklenen['yeni/ilk.txt'] = 'çığ\n'.encode()
            elif no == 5:
                self.beklenen['yeni/'+UZUN] = 'ışık\n'.encode()
            elif no == 8:
                self.beklenen['yeni/kopya.txt'] = self.ilk['is/not.txt']
            hata = {21: 'Yer açıp Ctrl+S ile kaydedin', 25: 'Salt okunur. Ctrl+Shift+S',
                    26: 'Ad kullanımda. Ctrl+Shift+S', 27: 'Dizini denetleyip kaydedin'}
            if no in hata:
                c.input(a[1])
                self.hucre(336, 326, 'Belge kaydedilemedi.', gorunum139.HATA, gorunum139.HATA_ON)
                self.hucre(336, 362, hata[no], gorunum139.HATA, gorunum139.HATA_ON)
                self.kayit(a[1])
                c.vurus('ret')
            else:
                self.metin(a[1], 'Kaydedildi', x, y)
            self.kapat(2 if no == 8 else 1, no in hata)
        elif no in (2, 3, 17):
            self.tus(a[0], 'Kopyala hedefi:' if no == 17 else 'Taşı hedefi:', 120, 136)
            if no == 17:
                self.beklenen['yeni/yedek.txt'] = self.ilk['is/not.txt']
            else:
                eski, yeni = ('is/ad.txt', 'is/son.txt') if no == 2 else ('is/git.txt', 'yeni/git.txt')
                self.beklenen[yeni] = self.beklenen.pop(eski)
            self.metin(a[1], 'İşlem tamamlandı')
            self.kapat()
        elif no == 4:
            self.tus(a[0], 'Çöpe taşınsın mı? E/H', 336, 326, gorunum139.BOLME, on=gorunum139.BEYAZ)
            eski = self.beklenen.pop('is/sil.txt')
            self.tus(a[1], 'Çöpe taşındı')
            self.tus(a[2], 'Çöp kutusu', 280, 160)
            self.sec(a[3].removesuffix(' seç'))
            self.beklenen['is/sil.txt'] = eski
            self.tus(a[4], 'Geri alındı')
            self.tus(a[5], 'sil.txt', 280, 176, IC, 6)
            self.kapat()
        elif no in (6, 28):
            self.tus(a[0], 'Bul:', 136, 168)
            self.metin(a[1], 'Bulundu' if no == 6 else 'Bulunamadı', 136, 640)
            self.kapat(2)
        elif no == 7:
            self.tus(a[0], 'Aranan:', 136, 168)
            for s, yazi in zip(a[1:4], ['Yerine:', '1 tek, 2 tümü:', 'Değiştirilen 2'], strict=True):
                self.metin(s, yazi, 136, 640 if yazi == 'Değiştirilen 2' else 168)
            self.hucre(200, 192, 'eni yeni')
            self.tus(a[4], 'ski eski', 200, 192, IC)
            self.kapat(2)
        elif no in (9, 30):
            self.tus(a[0], 'Kaydetmeden kapat? E/H', 336, 326, gorunum139.BOLME, on=gorunum139.BEYAZ)
            self.tus(a[1], 'taslak', 176, 160, IC)
            if no == 30:
                assert a[2:4] == ['Alt+F1', 'Kapat']
                m.menu(c, 11, self.once, False)
                self.once = 11
                self.hucre(336, 326, 'Kaydetmeden kapat? E/H', gorunum139.BOLME, gorunum139.BEYAZ)
                self.kayit('Menüden çıkış')
                self.tus(a[4], 'taslak', 176, 160, IC)
            self.kapat(kirli=True)
        elif no == 10:
            self.beklenen['yeni/selam.txt'] = b'merhaba\n'
            self.metin(a[0], 'Dosya hazır', 104, 144, IC, 26)
            assert a[1] == 'Dosyalar'
            self.ac(1)
            self.dosya(a[2])
            self.hucre(200, 192, 'erhaba')
            self.kapat(2)
        elif no in (11, 19):
            self.resim(1)
            for ad in a:
                if ad == '+':
                    c.vurus('4', 'shift')
                else:
                    c.vurus(ad)
                self.resim(2 if ad == '+' else 1)
                self.kayit(ad)
            self.kapat(2)
        elif no == 12:
            assert bas == a[2] == 'Ayarlar'
            self.ac(4)
            self.tema = True
            self.tus(a[0], 'Karşıt  F3', 360, 188, IC)
            self.tus(a[1], 'Terminal 1', 104, 72, m.ODAK)
            self.ac(4)
            self.hucre(360, 188, 'Karşıt  F3')
            fat = self.fat()
            if isinstance(c, m.Tablet):
                assert fat.get('/SISTEM/masa-0') == bytes([1, 0])
            else:
                assert ayar_dosyasi(fat, 'erisim') == b'11\n'
            self.tema = False
            self.tus('F3', 'Normal  F3', 360, 188, IC)
            self.kapat()
        elif no == 13:
            self.ac(6)
            from kosucu.masa120 import liste
            _, self.son = eslesme(c, 120, 192, 192, 16, liste(), 'Süreç sütunları')
            self.tus(a[0], 'Bellek %  10 dk', 512, 352, IC)
            self.kapat()
        elif no == 14:
            assert bas == 'Terminal aç'
            for n, yon in enumerate(a, 2):
                if n == 6:
                    assert yon.startswith('Ctrl+Alt+Sağ, ')
                    c.vurus('right', 'ctrl', 'alt')
                    yon = yon.split(', ')[1]
                self.ac(0, pencere=n)
                yatay, dikey = yon.split('/')
                x = {'Sol': 8, 'Sağ': 648}[yatay]
                y = {'Üst': 8, 'Alt': 396}[dikey]
                c.vurus('left' if x == 8 else 'right', 'meta_l')
                self.hucre(x, 8, f'Terminal {n}', m.ODAK)
                self.kayit('Super+'+yatay)
                c.vurus('up' if y == 8 else 'down', 'meta_l')
                self.hucre(x, y, f'Terminal {n}', m.ODAK)
                self.kayit('Super+'+dikey)
            assert n == 8
            for _ in range(3):
                c.vurus('f4', 'alt')
            c.vurus('left', 'ctrl', 'alt')
            self.hucre(648, 396, 'Terminal 5', m.ODAK)
            self.kayit('ilk masa')
            self.kapat(4)
        elif no in (15, 16):
            fare = no == 16
            assert bas == ('Menüye tıkla' if fare else 'Alt+F1')
            for i in m.UYG:
                self.ac(i, fare)
                if fare:
                    m.dokun(c, 112+m.GEN[i]-12, 108)
                else:
                    c.vurus('f4', 'alt')
                self.hucre(104, 72, 'Terminal 1', m.ODAK)
                self.kayit('kapat')
            return
        elif no == 18:
            self.tus(a[0], '[F] not.txt', 280, 176, gorunum139.SECIM, on=gorunum139.BEYAZ)
            self.kapat()
        elif no in (20, 22, 29):
            ileti = {20: 'Pano: Ctrl+C ve Ctrl+V', 22: 'Program bulunamadı', 29: 'Dizin acilamadi'}
            self.metin(a[0], ileti[no], 104, 128, IC, 27)
            if no in (22, 29):
                self.hucre(320, 294, 'Program bulunamadı.' if no == 22 else 'Dizin açılamadı.', gorunum139.HATA, gorunum139.HATA_ON)
                c.vurus('ret')
            return
        elif no == 23:
            self.hucre(352, 358, 'Resim açılamadı: bozuk veya uyumsuz', gorunum139.HATA, gorunum139.HATA_ON)
            c.vurus('ret')
            self.kapat(2)
        elif no == 24:
            self.tus(a[0], 'aaaaason', 848, 192, IC)
            self.tus(a[1], 'Satıra git:', 136, 168)
            self.metin(a[2], 'Satır bulunamadı', 136, 640)
            self.kapat(2)
        else:
            raise ValueError(no)
        self.kayit('kapat')


def tur(oturum, plan):
    for no, adim in plan:
        print('İŞ', no, *adim, flush=True)
        try:
            oturum.is_yap(no, adim)
        except Exception:
            # Geçici diski silmeden önce yalnız son gözlemi sakla.
            son = oturum.c.w/'alan127.ppm'
            if son.is_file():
                with NamedTemporaryFile(dir='build', prefix=f'hata127-{no}-',
                                        suffix='.ppm', delete=False) as yedek:
                    yedek.write(son.read_bytes())
                    print('Son ekran', yedek.name)
            print('Son seri', oturum.seri.read_bytes()[-320:], flush=True)
            raise
    assert oturum.sira > 0
    return oturum.beklenen


def uzun(o, plan, tohum, rapor):
    import random
    from statistics import median

    rng = random.Random(tohum)
    ilk = None
    satirlar = []
    while ilk is None or o.tik-ilk < 360000:
        sira = list(plan)
        rng.shuffle(sira)
        o.cizimler = []
        tur(o, sira)
        o.terminal_dolu = True
        o.beklenen = o.ilk.copy()
        o.metin('calistir /ev/yaz.elf sifirla', 'Tur temiz', 104, 128, IC, 27)
        if ilk is None:
            ilk = o.tik
        # Çocuğun çıktısı tek başına çıkış kanıtı değil. Komut istemini bekle.
        o.hucre(104, 560, '> ')
        bos = o.c.bos_cerceve()
        assert len(o.cizimler) >= 30, len(o.cizimler)
        ortanca = median(o.cizimler)
        fark = 0 if not satirlar else satirlar[-1][0]-bos
        satirlar.append((bos, ortanca))
        rapor.write(f'{len(satirlar)}\t{o.tik-ilk}\t{bos}\t{fark}\t{ortanca}\t'
                    +','.join(str(i) for i, _ in sira)+'\n')
        rapor.flush()
        assert bos >= satirlar[0][0]-64, ('64 sayfadan çok büyüme', bos)
    a, b = butce(satirlar, o.tik-ilk)
    print('OTURUM127 OK', len(satirlar), o.tik-ilk, a, b)
    return o.beklenen


def kos(w, arm, plan, rapor=None, tohum=127):
    disk, sata, oku = hazirla(w, arm)
    bellek_bekle()
    if arm:
        img = Path('build/kem_os.img').resolve()
        with m.kabuk_ac(w/'arm', img, True, disk=disk, ek=(*m.EK, '-no-reboot')) as (s, q, _):
            c = m.Tablet(w, s, q, img)
            m.yonetici_giris(s)
            m.odak(c, 1)
            o = Oturum(c, s.seri, oku)
            son = tur(o, plan)
            c.vurus('esc')
            s.bekle(m.ISTEM)
            s.komut('sonuc', b'0\n')
            assert c.bos() == 3584 and m.arm_kaynak(c) == (0, 0, 0)
    else:
        with m.boot(w, disk, disk, sata, **{**m.ACILIS, 'ag_aygitlari': ('-nic', 'none')},
                    gop_coz=(1280, 800)) as (q, p, ser):
            c = m.acilis_konsolu(w, q, p, ser)
            bos = c.bos_cerceve()
            m.baslat(c)
            o = Oturum(c, ser, oku)
            son = uzun(o, plan, tohum, rapor) if rapor else tur(o, plan)
            m.kapat(c, len(c.output()))
            assert c.bos_cerceve() == bos
            c.shutdown()
    fat = oku()
    fat.verify_info()
    assert belgeler(fat) == son
    print('GÜNLÜK127 OK', 'ARM64' if arm else 'x86_64', len(plan), 'iş', o.sira, 'olay')
    return son


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--mimari', choices=['arm', 'x86'])
    p.add_argument('--uzun', action='store_true')
    p.add_argument('--tohum', type=int, default=127)
    a = p.parse_args()
    plan = list(isler().items())
    bas = monotonic()
    if a.uzun:
        with NamedTemporaryFile('w', encoding='utf-8', dir='build', prefix='oturum127-',
                                suffix='.tsv', delete=False) as rapor:
            print('Rapor', rapor.name, 'tohum', a.tohum, flush=True)
            rapor.write('tur\ttık\tboş sayfa\tbüyüme\tçizim medyanı\tiş sırası\n')
            with TemporaryDirectory(dir='build', prefix='uzun127-') as d:
                kos(Path(d).resolve(), False, plan, rapor, a.tohum)
    else:
        sonuc = []
        for mimari in ([a.mimari] if a.mimari else ['arm', 'x86']):
            with TemporaryDirectory(dir='build', prefix='gunluk127-') as d:
                sonuc.append(kos(Path(d).resolve(), mimari == 'arm', plan))
        assert sonuc[0] == sonuc[-1]
    print('Süre', round(monotonic()-bas, 2), 'sn')


if __name__ == '__main__':
    main()
