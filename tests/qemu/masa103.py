"""FAT'tan başlayan EL0 masaüstünü QMP, PSF ve gerçek virtio girişiyle sına."""
from pathlib import Path
from tempfile import TemporaryDirectory
import sys

from arm_ramfb_kahin import kabuk_ac
from arm_kabuk_parite import ISTEM
from bekle import bekle
from dalga43_arm import EK, tikla, tus, veri_fat
from masa100 import BOZUK, KAYNAK, ODAK, PNG, TR, hucre, jpeg, klavye, menu, dosyalar, duzenle, resim, dogrula
from smp_kahin import sayac, semboller
from surec_elf import derle
from uefi_kabuk_kahin import keys


class Masa:
    def __init__(self, w, c, q, imaj):
        self.w, self.p, self.q = w, c.surec, q
        self.sim = semboller(imaj.with_suffix('.elf'))

    def vurus(self, ad, *ek):
        ek = tuple(x for x in ek if x)
        # Aygıtta boş tanıtıcı yoksa QEMU raporu sessizce atar. Her basış
        # ve bırakış birer EV_KEY ve SYN tüketir. Çizim bitişini bekleme.
        def bos():
            sahip = sayac(self.q, self.w, self.sim['avk_sahip'])
            if not sahip:
                return 0
            b = (sahip+4095) & -4096
            return (sayac(self.q, self.w, b+1026, 2)-sayac(self.q, self.w, b+1282, 2)) & 65535
        bekle('Klavye tanıtıcıları', bos, lambda n: 4*(1+len(ek)) <= n <= 64, surec=self.p)
        tus(self.q, ad, *ek)

    def tikla(self, x, y):
        tikla(self.q, x, y, 1280, 800)

    def input(self, metin):
        tr = {'&': ('6', True), 'ü': ('bracket_right', False), 'ö': ('comma', False),
              '-': ('equal', False), '_': ('equal', True)}
        for ch in metin+'\n':
            ad, buyuk = tr.get(ch, keys(ch))
            self.vurus(ad, 'shift' if buyuk else None)

    def bos(self):
        return sayac(self.q, self.w, self.sim['ael_bos'])


def pencere(c, tur):
    def odak(i):
        hucre(c, 104+16*(i-1), 72+32*((i-1)%6), f'Terminal {i}', arka=ODAK)
    for i in range(2, 11):
        c.vurus('f1', 'alt')
        c.vurus('ret')
        odak(i)
    for i in range(9, 0, -1):
        c.vurus('f4', 'alt')
        odak(i)
    # İlk yeniden kullanımda dokunulan heap sayfalarını da başlangıca kat.
    for _ in range(10):
        menu(c, 'Terminal 2', 0)
        c.vurus('f4', 'alt')
        odak(1)
    once = c.bos()
    for i in range(tur):
        menu(c, 'Terminal 2', 0)
        c.vurus('f4', 'alt')
        odak(1)
        if (i+1) % 10 == 0:
            son = c.bos()
            assert son == once, (i, once, son)
    print('EL0 on pencere, aç-kapat', tur, 'boş çerçeve', once, c.bos())


def kos(w, imaj, elf, secim):
    veri = {'bin': {'masaustu.elf': elf.read_bytes()},
            'ayarlar': {'sistem.cfg': b'ekran=1280x800\n'}}
    if secim == 'izle':
        veri['bin']['yuk.elf'] = (w/'yuk.elf').read_bytes()
    if secim in ('klavye', 'dosya'):
        veri['is'] = {'asli.bin': KAYNAK, 'dolu.bin': b'dokunma', 'not.txt': ('eski eski '+TR).encode()}
        veri['foto'] = {'a.png': PNG[1], 'b.jpeg': jpeg()[0], 'c.png': BOZUK[1]}
        # ARM örnek diskinde kökte üç hazır girdi var. İki sınama
        # dizinini de ilk altı satırda tut, seçim sırasını PSF'den bul.
        veri['bin'] = veri.pop('bin')
    with kabuk_ac(w/'vm', imaj, True, dosyalar=veri, ek=(*EK, '-smp', '2', '-no-reboot')) as (seri, q, _):
        c = Masa(w, seri, q, imaj)
        seri.yaz(b'baslat masaustu oturum\n')
        hucre(c, 104, 72, 'Terminal 1', arka=ODAK)
        # Bindirilmiş eski masaüstü bu TTBR ve SVC çerçevesini üretmez.
        adres = sayac(q, w, c.sim['ael_isler'])
        r = sayac(q, w, adres)
        assert r and 0 < c.bos() < 3584
        bekle('EL0 olay bekleme', lambda: sayac(q, w, r+72), lambda n: n == 66, surec=c.p)
        sp = sayac(q, w, r)
        assert 0x54200000 <= sayac(q, w, sp+248) < 0x54600000
        if secim == 'klavye':
            klavye(c)
        elif secim == 'dosya':
            dosyalar(c, kurulu=False)
            duzenle(c)
            resim(c)
        elif secim == 'izle':
            menu(c, 'Görev yöneticisi', 6)
            c.vurus('tab', 'alt')
            hucre(c, 104, 72, 'Terminal 1', arka=ODAK)
            c.input('calistir /ev/bin/yuk.elf')
            hucre(c, 104, 144, 'Gorev yuku hazir', satirlar=5, sure=20)
            c.vurus('tab', 'alt')
            hucre(c, 272, 224, '/ev/bin/yuk.elf', sure=20)
            c.tikla(152, 229)
            hucre(c, 160, 224, '>', sure=20)
            c.vurus('delete')
            hucre(c, 336, 326, 'PID 2 sonlandırılsın mı?', on=0xffffff, arka=0x101720, sure=20)
            c.vurus('ret')
            hucre(c, 120, 608, 'Sonlandırma istendi', arka=0x223249, sure=20)
            hucre(c, 272, 224, '       ', sure=20)
            c.vurus('f4', 'alt')
            hucre(c, 104, 72, 'Terminal 1', arka=ODAK)
            assert sayac(q, w, adres+8) == 0
        elif secim == 'pencere':
            pencere(c, 100)
        else:
            menu(c, 'Terminal 2', 0)
            c.vurus('f4', 'alt')
            hucre(c, 104, 72, 'Terminal 1', arka=ODAK)
        c.vurus('esc')
        seri.bekle(ISTEM)
        seri.komut('sonuc', b'0\n')
        assert c.bos() == 3584 and sayac(q, w, adres) == 0
    if secim == 'klavye':
        fat = veri_fat(w/'vm/disk.img')
        fat.verify_info()
        assert 'yeni' in {ad.casefold() for ad in fat.get('/IS')}
        assert fat.get('/IS/not.txt') == ('xyeni yeni '+TR).encode()
    if secim == 'dosya':
        fat = veri_fat(w/'vm/disk.img')
        dogrula(fat)
        assert fat.get('/FOTO/a.png') == PNG[1] and fat.get('/FOTO/b.jpeg') == jpeg()[0]
    print('ARM64 EL0 masaüstü', secim, 'OK')


if __name__ == '__main__':
    with TemporaryDirectory(dir='build', prefix='m103-') as tmp:
        kok = Path(tmp).resolve()
        elf = kok/'masaustu.elf'
        derle(sys.argv[1], Path('test/kullanici/masaustu.kem'), elf, arm=True)
        for ad in sys.argv[2:] or ['acilis']:
            w = kok/ad
            w.mkdir()
            if ad == 'izle':
                derle(sys.argv[1], Path('test/kullanici/dalga43_gorev_yuku.kem'), w/'yuk.elf', arm=True)
            kos(w, Path('build/kem_os.img').resolve(), elf, ad)
