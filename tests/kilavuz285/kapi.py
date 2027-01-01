"""Gerçek virtio tuşlarını, PSF hücrelerini, seri satırları ve FAT'ı karşılaştır."""
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic

from oturum import EK, IMAJ, REHBER, kur, m
from yardim285 import MASA, metinler, oku
from soz285 import BAG, SERI, TERMINAL, dogrula
from arm_kabuk_parite import ISTEM
from boz285 import olc
import kare285
import gorunum139 as r


def yazi(c, yer, metin, **ayar):
    return m.hucre(c, *yer, metin, sure=3, **ayar)


def baslik(c, ad='Terminal 1'):
    yazi(c, r.baslik(1 if ad == 'Terminal 1' else 2), ad, arka=r.ODAK)


def masa(c):
    baslik(c)
    yazi(c, r.cubuk_klavye(1280, 800), 'TR-Q', on=r.IPUCU, arka=r.ALT)
    c.input(TERMINAL[0])
    yazi(c, r.hucre(1, satir=1), 'Komutlar: pwd cd echo ls')
    for i, satir in enumerate(metinler(oku(REHBER))[:2], 3):
        yazi(c, r.hucre(1, satir=i), satir)
    c.input(TERMINAL[1])
    yazi(c, r.hucre(1), '/ev', satirlar=12)
    c.input(TERMINAL[2])
    yazi(c, r.hucre(1), 'merhaba', satirlar=15)
    c.vurus('f1', 'meta_l')
    yazi(c, r.yalin(2), 'Türkçe klavye düzenleri')
    c.vurus('pgdn')
    yazi(c, r.yalin(2, satir=1), 'Türkçe Q ve Türkçe F düzenleri')
    c.vurus('esc')
    baslik(c)


def dosya(c):
    v = c.vurus
    v('d', 'alt')
    baslik(c, 'Dosyalar')
    v('f1')
    yazi(c, r.hucre(2), 'Ctrl+C Kopyala   Ctrl+V Yapıştır', satirlar=16)
    kare285.kaydet(c, 'dizin')
    v('esc')
    v('f7')
    v('f1')
    yazi(c, r.hucre(2), 'F9 Boşalt', satirlar=6)
    v('esc')
    v('f7')
    m.ac(c, 'oku.htm')
    x, y = r.yalin(3)
    yazi(c, (x, y+16), '/ev/oku.htm')
    yazi(c, (x, y+48), 'KEMGU-OS ile bir oturum', on=r.BEYAZ)
    for sira, (hedef, ad) in enumerate(BAG, 1):
        for _ in range(sira):
            v('tab')
        yazi(c, (x, y+32), '#'+hedef)
        v('ret')
        yazi(c, (x, y+16), '/ev/oku.htm#'+hedef)
        # Son başlıklar pencereyi dolduracak kadar yukarı kaymayabilir.
        yazi(c, (x, y+48), ad, on=0x9dd9ff, satirlar=16)
        if hedef == 'dosya':
            kare285.kaydet(c, 'bag', True)
        v('left', 'alt')
        yazi(c, (x, y+48), 'KEMGU-OS ile bir oturum', on=r.BEYAZ)
        print('BAĞ285', hedef)
    v('f', 'ctrl')
    yazi(c, (x, y+32), 'Bulunacak metin')
    c.input('pusula')
    yazi(c, (x+8*len('Ctrl+F ile aramayı aç. '), y+48), 'pusula', on=r.BEYAZ, arka=r.PANEL)
    kare285.kaydet(c, 'arama', True)
    v('f3')
    yazi(c, (x, y+48), 'Pusula', on=r.BEYAZ, arka=r.PANEL, satirlar=16)
    v('f4', 'alt')
    baslik(c, 'Dosyalar')
    v('c', 'ctrl')
    yazi(c, r.durum(), 'Dosya panoda', arka=r.ALT)
    v('v', 'ctrl')
    yazi(c, r.kutu(1280, 800), 'Hedef zaten var', on=r.HATA_ON, arka=r.HATA)
    v('esc')
    v('f4', 'alt')
    baslik(c)


def ag(c):
    c.vurus('a', 'alt')
    baslik(c, 'Ayarlar')
    c.vurus('f1')
    yazi(c, r.hucre(2, satir=1), 'Ağ aygıtı bulunamadı')
    yazi(c, r.hucre(2, satir=2), 'lo  127.0.0.1/8')
    kare285.kaydet(c, 'ag')
    c.vurus('f4', 'alt')
    baslik(c)


def seri(k):
    k.bekle(ISTEM)
    k.komut('sonuc', b'0\n')
    for ad, yanit in SERI:
        k.komut(ad, (yanit+'\n').encode() if yanit else b'')
    k.yaz(b'kapat\n')
    assert k.surec.wait(timeout=6) == 0
    kayit = k.seri.read_bytes()
    assert kayit.count(b'GIRIS HAZIR') == 1 and b'ARM PSCI SYSTEM_OFF' in kayit


def dene(w):
    dogrula(oku(REHBER), oku(MASA))
    disk = kur(w)
    with m.kabuk_ac(w/'q', IMAJ, True, disk=disk, ek=EK) as (k, q, _):
        c = m.Tablet(w, k, q, IMAJ)
        m.yonetici_giris(k)
        for islem in (masa, dosya, ag):
            islem(c)
            c.hazir()
            print(islem.__name__, 'OK')
        c.vurus('esc')
        seri(k)
    fat = m.veri_fat(disk)
    fat.verify_info()
    assert fat.get('/not') == b'ilk'
    assert fat.get('/oku.htm') == REHBER.read_bytes()


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimleri açın')
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--kare-yaz', action='store_true')
    ayar = p.parse_args()
    bas = monotonic()
    print('BOZ285', olc())
    with TemporaryDirectory(dir='build', prefix='k285-') as td:
        w = Path(td).resolve()
        dene(w)
        kare285.denetle(w, ayar.kare_yaz)
    print(f'KILAVUZ285 OK {monotonic()-bas:.2f} sn')
