"""H6 kabulü. Girdi ve doğrulama yalnız açık seri kabuk üzerinden yapılır."""
import argparse
import json
import os
from pathlib import Path
import re
import sys
from time import monotonic, sleep

KOK = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(KOK/d) for d in ('tools', 'tests/qemu', 'tests/drivers/uart',
                                     'tests/drivers/disk', 'tests/drivers/ag', 'tools/codex')]
from yuk.uzun107 import komut, dogrula, alan, karar, baglan, Kopma, tekrar
from yuk.kabul_egilim import egilim
from yuk.piksel108 import ILK, IKI, AYAR, GOREV, RESIM, beklenen


class Masa:
    def __init__(self, s, gen, yuk):
        self.s, self.gen, self.yuk = s, gen, yuk
        self.secim = 0
        self.adim = 0
        self.kareler = []

    def denetle(self, ad, p=ILK, *icerik, veri=None):
        if veri is None:
            veri = komut(self.s, 'ekran ozet liste' if p == GOREV else 'ekran ozet')
        gelen = [r for r in veri.splitlines() if r.startswith(b'EKRAN OZET')]
        hedef = beklenen(self.gen, self.yuk, p, *icerik)
        if gelen != hedef:
            raise ValueError(f'{ad} ekran farkı {gelen!r}, beklenen {hedef!r}')
        self.kareler.append((ad, gelen))
        self.adim += 1
        print(ad, *[r.decode() for r in gelen], sep='\n', flush=True)

    def olay(self, k):
        komut(self.s, 'masa '+k, b'MASA KUYRUK\n')
        dogrula(self.s.bekle(b'MASA ISLENDI\n', sure=20))

    def tus(self, kod, mod=0, harf=0):
        self.olay(f'tus {kod} {harf} 2 {mod}')

    def yaz(self, yazi):
        for c in yazi:
            self.tus(30, 0, ord(c))

    def ac(self, sira):
        self.tus(59, 4)
        for _ in range(abs(sira-self.secim)):
            self.tus(336 if sira > self.secim else 328)
        self.secim = sira
        self.tus(28)

    def kapat(self, ad):
        self.tus(62, 4)
        self.denetle(ad+' kapandı')

    def uygulamalar(self):
        self.terminal()
        komut(self.s, 'yaz a dene')
        self.dosyalar()
        for ad in ('a', 'b'):
            komut(self.s, 'sil '+ad)
        self.duzenle()
        komut(self.s, 'sil c')
        komut(self.s, 'cp /ev/bin/renk.png r.png')
        self.resim()
        komut(self.s, 'sil r.png')
        self.ayarlar()
        self.gorev()

    def terminal(self):
        self.ac(0)
        self.denetle('Terminal', IKI)
        self.yaz('echo ok')
        self.tus(28)
        self.denetle('Komut', IKI, '', 'echo ok')
        self.kapat('Terminal')

    def icerik(self, komut_adi, veri):
        komut(self.s, komut_adi, veri)

    def dosyalar(self):
        self.ac(1)
        self.denetle('Dosyalar', IKI, 'Dosyalar', 'a')
        self.tus(336)
        self.tus(63)
        self.yaz('b')
        self.tus(28)
        self.icerik('cat /ram/b', b'\ndene\n')
        self.denetle('Kopyala', IKI, 'Dosyalar', 'a')
        self.kapat('Dosyalar')

    def duzenle(self):
        self.ac(2)
        self.denetle('Düzenle', IKI, 'Düzenle')
        self.yaz('merhaba')
        self.tus(31, 2)
        self.yaz('c')
        self.tus(28)
        self.icerik('cat /ram/c', b'\nmerhaba\n')
        self.denetle('Kaydet', IKI, 'Düzenle', 'merhaba')
        self.kapat('Düzenle')

    def resim(self):
        self.ac(1)
        self.denetle('PNG dosyası', IKI, 'Dosyalar', 'r.png')
        self.tus(336)
        self.tus(28)
        self.denetle('Resim aç', RESIM, 'Görüntüleyici')
        self.tus(62, 4)
        self.denetle('Görüntüleyici kapandı', IKI, 'Dosyalar', 'r.png', True)
        self.kapat('Dosyalar')

    def ayarlar(self):
        self.ac(4)
        self.denetle('Ayarlar', AYAR, 'Ayarlar')
        self.tus(61)
        self.denetle('Karşıt tema', AYAR, 'Ayarlar', '', False, True)
        for _ in range(3):
            self.tus(61)
        self.denetle('Normal tema', AYAR, 'Ayarlar')
        self.kapat('Ayarlar')

    def gorev(self):
        v = komut(self.s, 'sunucu http /ram &')
        pid, = re.findall(rb'^pid=(\d+)$', v, re.M)
        pid = int(pid)
        if b'HTTP dinliyor 8080\n' not in v:
            dogrula(self.s.bekle(b'HTTP dinliyor 8080\n', sure=15))
        self.ac(6)
        self.denetle('Görev yöneticisi', GOREV, 'Görev yöneticisi')
        # PID sarınca sunucu ilk yuvayı alabilir. İki görünüm de yuva sırasındadır.
        satirlar = re.findall(rb'^(\d+) \S+ (\S+) ', komut(self.s, 'ps'), re.M)
        if len(satirlar) != 2:
            raise ValueError(f'Beklenmeyen süreçler {satirlar}')
        hedef = satirlar.index((str(pid).encode(), b'SUNUCU.ELF'))
        for _ in range(hedef+1):
            self.tus(336)
        self.tus(339)
        self.tus(28)
        komut(self.s, f'bekle {pid}', f'pid={pid} SONLANDIRILDI: sonlandir'.encode())
        self.denetle('Durdur', GOREV, 'Görev yöneticisi')
        self.kapat('Görev yöneticisi')

    def fare(self, x, y, a=None, b=None):
        if a is None:
            a, b = x, y
        for u, v, bas in ((x,y,0), (x,y,1), (a,b,1), (a,b,0), (500,450,0)):
            self.olay(f'fare {u} {v} {bas}')

    def birlesik(self, tus, kod, mod):
        self.olay(f'tus {tus} 0 1 0')
        self.tus(kod, mod)
        self.olay(f'tus {tus} 0 0 0')

    def pencere(self, fare):
        g, h = self.gen//2, self.yuk-24
        sol, sag = (2,0,0,g,h), (2,g,0,g,h)
        if fare:
            self.fare(40, self.yuk-13)
            self.fare(44, ((h+8)//16-9)*16+6)
        else:
            self.ac(0)
        self.denetle('Fare' if fare else 'Klavye', IKI)
        if fare:
            self.fare(120,82,224,130)
            self.denetle('Taşı', (2,184,120,272,160))
            self.fare(224,130,0,200)
        else:
            self.tus(333, 4)
            self.denetle('Taşı', (2,88,72,272,160))
            self.birlesik(347,331,0)
        self.denetle('Sol yarı', sol, '', '', False, False, not fare)
        if fare:
            self.fare(140,10,self.gen-1,200)
        else:
            self.birlesik(347,333,0)
        self.denetle('Sağ yarı', sag)
        for x, p in ((110, ILK), (225, sag)):
            if fare:
                self.fare(x, h+12)
            else:
                self.birlesik(56,15,4)
            self.denetle('Odak', p, '', '', False, False, False, p==ILK)
        if fare:
            self.fare(self.gen-32,10)
        else:
            self.tus(15)
            self.tus(28)
        self.denetle('Küçült')
        if fare:
            self.fare(225,h+12)
        else:
            self.birlesik(56,15,4)
        self.denetle('Geri getir', sag)
        if fare:
            self.fare(self.gen-12,10)
            self.denetle('Fare kapandı')
        else:
            self.kapat('Klavye')


def tur(s, kip=None, kareler=None):
    komut(s, 'cd /ram')
    komut(s, 'pwd', b'\n/ram\n')
    if komut(s, 'ls /ram').split(b'ls /ram\n')[-1] != b'KABUK_HAZIR\n':
        raise ValueError('Kabul için boş /ram gerekli')
    komut(s, 'masaustu ac')
    try:
        v = dogrula(s.bekle(b'MASAUSTU HAZIR ', sure=45)+s.bekle(b'\n', sure=5))
        boy = alan(v, rb'^MASAUSTU HAZIR (\d+)x(\d+)$')
        if (kip and boy != kip) or boy not in ((1024,768), (1280,800), (1920,1080)):
            raise ValueError(f'Beklenmeyen ekran {boy}')
        masa = Masa(s, *boy)
        masa.denetle('İlk pencere', veri=komut(s, 'echo tek', b'\ntek\n'))
        komut(s, 'masa kayit ac', b'MASA KAYIT ACIK\n')
        masa.uygulamalar()
        masa.pencere(False)
        masa.pencere(True)
        if kareler is not None:
            kareler.extend(masa.kareler)
        komut(s, 'masa kayit kapat', b'MASA KAYIT KAPALI\n')
    except Kopma:
        raise
    except Exception:
        tekrar(lambda: toparla(s))
        raise
    komut(s, 'masaustu kapat')
    dogrula(s.bekle(sure=30))
    v = komut(s, 'sistem durum', b'KAYNAK surec fd soket 0 0 0\n')
    heap, gecici, ms, bos = alan(v, rb'^CANLI heap tur (\d+) (\d+)\nCALISMA ms (\d+)\n'
                                   rb'SAYFA bos kullanilan tepe (\d+) \d+ \d+$')
    if not 0 < gecici < heap or not bos:
        raise ValueError('Kaynak sayacı geçersiz')
    return dict(heap=heap-gecici, ham=heap, gecici=gecici, ms=ms, cerceve=bos, fd=0,
                soket=0, adim=masa.adim)


def toparla(s):
    # Yalnız başlangıçta boş olduğu doğrulanmış kabul oturumunu temizle.
    v = dogrula(s.komut('masaustu kapat', sure=20))
    if b'HATA masaustu acik degil' not in v:
        dogrula(s.bekle(sure=30))
    ps = komut(s, 'ps')
    for pid in re.findall(rb'^(\d+) \S+ SUNUCU\.ELF ', ps, re.M | re.I):
        dogrula(s.komut(f'oldur -SONLANDIR {int(pid)}'))
    for ad in ('a', 'b', 'c', 'r.png'):
        dogrula(s.komut('sil /ram/'+ad))


def kos(s, sure, kip=None):
    def ornek():
        try:
            return tur(s, kip)
        except Kopma:
            tekrar(lambda: toparla(s))
            raise

    # Bağlantı koparsa yalnız bu oturumda oluşturulan dosyaları kaldırabilmek için
    # ilk turdan önce boş dizin ve süreç tablosu şartını bağımsız olarak doğrula.
    tekrar(lambda: komut(s, 'sistem durum', b'KAYNAK surec fd soket 0 0 0\n'))
    if tekrar(lambda: komut(s, 'ls /ram')).split(b'ls /ram\n')[-1] != b'KABUK_HAZIR\n':
        raise ValueError('Kabul için boş /ram gerekli')
    if not sure:
        print(tekrar(ornek))
        return []
    if sure < 180 or sure % 60:
        raise ValueError('Süre en az üç tam dakika olmalı')
    for _ in range(2):
        tekrar(ornek)
    bas = monotonic()
    kayit = []
    for i in range(1, sure//60+1):
        sleep(max(0, bas+i*60-monotonic()))
        ortalama = os.getloadavg()[0] if hasattr(os, 'getloadavg') else None
        once = monotonic()
        r = tekrar(ornek)
        r.update(sn=monotonic()-bas, tur=i, gecikme_ms=round((monotonic()-once)*1000, 2),
                 kopma=getattr(s, 'kopma', 0), yuk=ortalama)
        print(json.dumps(r), flush=True)
        if r['sn'] >= (i+1)*60 or (kayit and r['ms'] <= kayit[-1]['ms']):
            raise ValueError('Dakika kaçtı veya konuk saati geri döndü')
        kayit.append(r)
    sonuc = karar(kayit, sure//60)
    sonuc["gecikme_ms_dakika"] = egilim([r["tur"] for r in kayit],
                                          [r["gecikme_ms"] for r in kayit])
    if any(r["yuk"] is None or r["yuk"] > 20 for r in kayit):
        sonuc["gecikme_karari"] = "ÖLÇÜLEMEDİ"
    print(json.dumps(sonuc, ensure_ascii=False), flush=True)
    if sonuc['sorun']:
        raise ValueError('Kaynak eğimi '+str(sonuc['sorun']))
    return kayit


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--seri', required=True, help='Seri aygıt veya unix:/soket/yolu')
    p.add_argument('--sure', type=int, default=3600, help='Saniye, 0 tek deneme')
    p.add_argument('--gunluk', type=Path, default=Path('build/masa108.jsonl'))
    a = p.parse_args()
    with a.gunluk.open('a', encoding='utf-8') as log, baglan(a.seri, log) as hat:
        kos(hat, a.sure)
