"""Yalnız virtio klavye ile üretim masaüstünü RAMFB ve FAT üzerinden sına."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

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
    v('esc')
    cubuk(c, 'TR-Q')
    baslik(c)


def kos(w, kaynak, isler):
    elf = w/'masaustu.elf'
    m.derle('build/codegen', kaynak, elf, arm=True)
    img = Path('build/kem_os.img').resolve()
    disk = m.disk_kur(w, {'bin': {elf.name: elf.read_bytes()},
                          'ayarlar': {'sistem.cfg': b'ekran=1280x800\nklavye=tr-q\n'}}, yonetici=True)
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
    m.veri_fat(disk).verify_info()
    print('KLAVYE278 OK', len(isler))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    with TemporaryDirectory(dir='build', prefix='k278-') as td:
        kos(Path(td).resolve(), KAYNAK, [kutu, isaret])
