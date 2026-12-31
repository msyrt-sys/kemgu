"""Yalnız virtio klavye ile üretim masaüstünü RAMFB ve FAT üzerinden sına."""
from io import BytesIO
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from PIL import Image

sys.path.insert(0, 'tests/masa218')
from olc import KAYNAK, m, screendump, bekle
from arm_kabuk_parite import ISTEM
import gorunum139 as r


def cubuk(c, yazi):
    m.hucre(c, *r.cubuk_klavye(1280, 800), yazi, on=r.IPUCU, arka=r.ALT, sure=4)


def baslik(c, ad='Terminal 1', no=1, dx=0, dy=0):
    x, y = r.baslik(no)
    m.hucre(c, x+dx, y+dy, ad, arka=r.ODAK, sure=4)


def pikseller(c, ad, *ornek):
    def gor():
        g, h, veri = screendump(c.q.f, c.w/'kare.ppm', c.q.response)
        assert (g, h) == (1280, 800)
        return [int.from_bytes(veri[i:i+3], 'big') for x, y, _ in ornek for i in [3*(g*y+x)]]
    bekle(ad, gor, lambda renk: renk == [r for _, _, r in ornek], sure=4, surec=c.p)
    print('RGB278', ad, flush=True)


def onay(c, sol):
    # gorunum139.onay ile metin başlangıcı. Sağ kenardan 16 piksel
    # içeride 88 genişlikli iki düğme, ara 6 ve alt boşluk 12.
    x, y = r.kutu(1280, 800)
    sag = x-16+384-16-88
    alt = y-36+148-12-2
    renk = [r.BEYAZ, r.ARAC]
    pikseller(c, 'Vazgeç' if sol else 'Onayla',
              (sag+6, alt, renk[sol]), (sag-94+6, alt, renk[not sol]))


def kutu(c):
    v = c.vurus
    v('a', 'alt')
    baslik(c, 'Ayarlar', 2)
    v('f7')
    def gecikme(ms):
        m.hucre(c, *r.ayar(2, 11, deger=True), f'{ms} ms  F7', sure=4)
    gecikme(750)
    v('delete')
    m.hucre(c, *r.kutu(1280, 800), 'Varsayılana dönülsün mü?', on=r.BEYAZ, arka=r.BOLME, sure=4)
    onay(c, False)
    v('tab', 'shift')
    onay(c, True)
    v('ret')
    gecikme(750)
    v('delete')
    v('left')
    onay(c, True)
    v('right')
    onay(c, False)
    v('ret')
    gecikme(500)
    v('f4', 'alt')
    baslik(c)


def bosluk(c, bas):
    c.q.call('input-send-event', {'events': [{'type': 'key', 'data': {
        'down': bas, 'key': {'type': 'qcode', 'data': 'spc'}}}]})


def isaret(c):
    v = c.vurus
    v('insert', 'alt')
    cubuk(c, 'OK +')
    for ad in ('right', 'down'):
        v(ad, 'ctrl')
        v(ad)
        v(ad, 'shift')
    # İki eksende de 64 + 16 + 1. Konumun iki yanında artı imleci.
    pikseller(c, 'İşaretçi', (78, 81, r.BEYAZ), (81, 84, r.BEYAZ))
    # Başlığı Boşluk ile tutup sağa bir adım sürükle, yerine geri getir.
    # İmleç başlık metninin dışında kalsın.
    v('right', 'ctrl')
    v('right', 'ctrl')
    for yon, dx in [('right', 16), ('left', 0)]:
        for bas in (True, False):
            bosluk(c, bas)
            if bas:
                v(yon)
                baslik(c, dx=dx)
        c.hazir()
    v('esc')
    cubuk(c, 'TR-Q')
    baslik(c)


def baslik_odagi(c, no, sec):
    # İki 22 piksellik düğme, aralık ve sağ kenar dörder piksel.
    _, x, y, g, _ = r.pencere(1280, 800, no)
    sol = x+g-2*(22+4)
    renk = [r.BEYAZ if sec == i else t for i, t in enumerate((r.ARAC, r.KAPAT), 1)]
    pikseller(c, f'Başlık {sec}', (sol, y+3, renk[0]), (sol+26, y+3, renk[1]))


def pencere(c):
    v = c.vurus
    v('t', 'alt')
    baslik(c, 'Terminal 2', 2)
    v('spc', 'alt')
    baslik_odagi(c, 2, 1)
    v('tab')
    baslik_odagi(c, 2, 2)
    v('tab', 'shift')
    baslik_odagi(c, 2, 1)
    v('ret')
    baslik(c)
    v('tab', 'alt')
    baslik(c, 'Terminal 2', 2)
    v('tab', 'shift')
    baslik_odagi(c, 2, 2)
    v('esc')
    baslik_odagi(c, 2, 0)
    v('right', 'alt')
    v('down', 'alt')
    baslik(c, 'Terminal 2', 2, 8, 16)
    v('left', 'alt', 'shift')
    v('up', 'alt', 'shift')
    _, x, y, g, h = r.pencere(1280, 800, 2)
    pikseller(c, 'Boyut', (x+g-1, y+40, r.KENAR), (x+40, y+h-1, r.KENAR))
    v('t', 'alt')
    baslik(c, 'Terminal 3', 3)
    v('tab', 'alt', 'shift')
    baslik(c)
    v('tab', 'shift')
    baslik_odagi(c, 1, 2)
    v('ret')
    baslik(c, 'Terminal 3', 3)
    v('f4', 'alt')
    baslik(c, 'Terminal 2', 2, 8, 16)


def yardim(c):
    v = c.vurus
    v('f1', 'alt')
    v('down')
    v('down')
    v('tab', 'shift')
    v('ret')
    baslik(c, 'Dosyalar', 2)
    v('f1')
    m.hucre(c, *r.hucre(2), 'Ctrl+F Ara', satirlar=12, sure=4)
    v('esc')
    v('f7')
    v('f1')
    m.hucre(c, *r.hucre(2), 'F9 Boşalt', satirlar=6, sure=4)
    v('esc')
    v('f4', 'alt')
    baslik(c)
    v('f1', 'meta_l')
    m.hucre(c, *r.yalin(2), 'Türkçe klavye düzenleri', sure=4)
    v('spc', 'alt')
    v('ret')
    baslik(c)
    v('tab', 'alt')
    m.hucre(c, *r.yalin(2), 'Türkçe klavye düzenleri', sure=4)
    v('esc')
    baslik(c)


def duzen(c):
    # Menüde son seçim Dosyalar. F düzeninde S M'nin, A fiziksel
    # F'nin, H O'nun, E D'nin yerindedir (drivers/ps2/klavye_tr.kem).
    v = c.vurus
    v('f1', 'alt')
    v('down')
    v('ret')
    baslik(c, 'Düzenle', 2)
    v('a')
    for kod in ('s', 'm'):
        if kod == 'm':
            for ad in ('US', 'TR-F'):
                v('spc', 'ctrl', 'alt')
                cubuk(c, ad)
        print('CTRL278', kod, flush=True)
        v(kod, 'ctrl')
        m.hucre(c, *r.istem(), 'Kaydet:', arka=r.ALT, sure=4)
        v('esc')
        c.hazir()
    v('f4', 'alt')
    m.hucre(c, *r.kutu(1280, 800), 'Kaydetmeden kapat? E/H', on=r.BEYAZ, arka=r.BOLME, sure=4)
    v('o')
    c.hazir()
    v('f4', 'alt')
    v('d')
    baslik(c)
    v('f', 'alt')
    baslik(c, 'Ayarlar', 2)
    v('f4', 'alt')
    baslik(c)
    v('f1', 'shift', 'alt')
    v('up')
    v('ret')
    def soru():
        m.hucre(c, *r.kutu(1280, 800, 1), 'Bilgisayar kapatılsın mı?', on=r.BEYAZ, arka=r.BOLME, sure=4)
    soru()
    v('e')
    c.hazir()
    soru()
    v('o')
    c.hazir()
    v('spc', 'ctrl', 'alt')
    cubuk(c, 'TR-Q')


def kesit(c):
    # Sürükleme sonunda (209, 81) veya ilk açılışta (0, 0).
    # İki sınır da dahil, seçili alan 65 × 17 olmalı.
    v = c.vurus
    v('f12', 'meta_l', 'shift')
    v('insert', 'alt')
    cubuk(c, 'OK +')
    for yon, adet in [('left', 4), ('up', 2)]:
        for _ in range(adet):
            v(yon, 'ctrl')
    v('right')
    v('down')
    bosluk(c, True)
    v('right', 'ctrl')
    v('down')
    pikseller(c, 'Kesit', (16, 16, r.BASARI), (16, 22, r.BASARI))
    bosluk(c, False)
    c.hazir()
    v('esc')
    cubuk(c, 'TR-Q')


def kayit(fat):
    dizin = next(a for a in fat.directory(fat.root) if a.casefold() == 'resimler')
    ad, = [a for a in fat.get('/'+dizin) if a.casefold().endswith('.png')]
    with Image.open(BytesIO(fat.get('/'+dizin+'/'+ad))) as png:
        assert (png.format, png.mode, png.size) == ('PNG', 'RGB', (65, 17))
        png.load()
        print('PNG278', ad, png.size)


def kos(w, kaynak, isler, menu=None):
    elf = w/'masaustu.elf'
    m.derle('build/codegen', kaynak, elf, arm=True)
    img = Path('build/kem_os.img').resolve()
    ayarlar = {'sistem.cfg': b'ekran=1280x800\nklavye=tr-q\n'}
    if menu:
        ayarlar['menu'] = menu
    disk = m.disk_kur(w, {'bin': {elf.name: elf.read_bytes()}, 'ayarlar': ayarlar}, yonetici=True)
    ek = ('-device', 'virtio-keyboard-device', '-no-reboot')
    with m.kabuk_ac(w/'q', img, True, disk=disk, ek=ek) as (k, q, _):
        assert q.call('query-mice') == [], q.call('query-mice')
        assert len(q.call('query-cpus-fast')) == 1 and not q.call('query-kvm')['enabled']
        c = m.Tablet(w, k, q, img)
        m.yonetici_giris(k)
        baslik(c)
        c.hazir()
        cubuk(c, 'TR-Q')
        for islem in isler:
            print('IS278', islem.__name__, flush=True)
            islem(c)
            c.hazir()
        c.vurus('esc')
        k.bekle(ISTEM)
        k.komut('sonuc', b'0\n')
        assert k.seri.read_bytes().count(b'GIRIS HAZIR') == 1
    fat = m.veri_fat(disk)
    fat.verify_info()
    print('KLAVYE278 OK', len(isler))
    return fat


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    with TemporaryDirectory(dir='build', prefix='k278-') as td:
        fat = kos(Path(td).resolve(), KAYNAK, [kutu, isaret, yardim, duzen, pencere, kesit])
        kayit(fat)
