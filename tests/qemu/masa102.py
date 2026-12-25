"""Dalga 100 verisiyle gerçek RAMFB girişi, PSF, QMP ve kapalı FAT bölümü."""
import argparse
from functools import partial
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image

from arm_kabuk_parite import ISTEM
from arm_ramfb_kahin import kabuk_ac
from bekle import bekle
from dalga43_arm import EK, piksel_kahini, tikla, tus, veri_fat
from kabul89 import ODAK, SEC, yaz
from masa100 import BOZUK, KAYNAK, PNG, TR, dogrula, jpeg, dosya_adimlari, degistir, resim_adimlari
from masa_ozet import arm_hazir
from masa_temel import alan
from pencere89 import durum
from smp_kahin import sayac, semboller, bellek
import struct


def kos(w, imaj, ad, gorsel=None):
    def is_yuku(no):
        return f'yaz /ev/bas{no}.txt evet\n'.encode()+b'echo satir\n'*900+f'yaz /ev/son{no}.txt hayir\n'.encode()

    betikler = {ad: is_yuku(i) for i, ad in enumerate(('bir.ks', 'yuk.ks', 'iki.ks'), 1)}
    tarih = b''.join(f'gecmis {i}\n'.encode() for i in range(1, 1003))
    veri = {'ayarlar': {'sistem.cfg': b'ekran=1024x768\nklavye=tr-q\n'}}
    if ad == 'dosya':
        veri['is'] = {'asli.bin': KAYNAK, 'dolu.bin': b'dokunma', 'not.txt': ('eski eski '+TR).encode()}
        veri['foto'] = {'a.png': PNG[1], 'b.jpeg': jpeg()[0], 'c.png': BOZUK[1]}
    if ad == 'terminal':
        veri['bin'] = {**betikler, 'tarih.txt': tarih}
    with kabuk_ac(w/'vm', imaj, True, dosyalar=veri, ek=(*EK, '-smp', '2', '-no-reboot')) as (c, q, _):
        assert len(q.call('query-cpus-fast')) == 2
        sim = semboller(imaj.with_suffix('.elf'))
        assert sayac(q, w, sim['kas_adet']) == 2
        c.yaz(b'baslat masaustu oturum\n')
        assert arm_hazir(c)[0] == b'MASAUSTU HAZIR 1024x768'
        kare, hucre = piksel_kahini(w, c, q)
        bas = partial(tus, q)

        def kaydet(isim):
            if gorsel:
                gorsel.mkdir(exist_ok=True, parents=True)
                g, y, b = kare()
                Image.frombytes('RGB', (g, y), b).save(gorsel/f'codex102_{isim}.png')
            print('RAMFB', isim, 'OK')

        def gir(s, x=200, y=172):
            # Virtio girdi kuyruğu dolmadan konukta işlenen ön eki gözle.
            def ilerle(onek):
                if ad == 'terminal' and len(onek) % 8 == 0:
                    hucre(x, y, onek)
            yaz(bas, s, ilerle)
            bas('ret')

        def kapat(x=200, y=132, ad='Terminal'):
            bas('f4', 'alt')
            hucre(x, y, ad, arka=ODAK)

        hucre(200, 132, 'Terminal', arka=ODAK)
        if ad == 'dosya':
            bas('f2')
            hucre(104, 68, 'Dosyalar', arka=ODAK)

            def sec(ad, ac=False):
                bas('f', 'ctrl')
                hucre(104, 108, 'Ara ')
                gir(ad.rstrip('/'))
                hucre(104, 124, ad, arka=SEC)
                if ac:
                    bas('ret')

            def islem(tus, istem, yol, sonuc='İşlem tamamlandı'):
                bas(tus)
                hucre(104, 108, istem)
                gir(yol)
                hucre(104, 108, sonuc)

            sec('IS/', True)
            hucre(104, 92, '/ev/IS')
            def ac_yeni():
                sec('yeni/', True)
                hucre(104, 92, '/ev/IS/yeni')

            dosya_adimlari(islem, sec, ac_yeni, lambda: kaydet('dosyalar'))
            bas('delete')
            hucre(104, 108, 'Çöpe taşı? Enter/Esc')
            bas('ret')
            hucre(104, 108, 'İşlem tamamlandı')
            bas('backspace')
            hucre(104, 92, '/ev/IS')
            sec('not.txt', True)
            hucre(120, 100, 'eski eski '+TR)
            def yanit(istem, s):
                hucre(120, 116, istem, arka=SEC)
                gir(s)

            def denetle(sozcuk, ilk):
                if ilk:
                    hucre(120, 116, 'Değiştirilen 2', arka=SEC)
                hucre(120, 100, (sozcuk+' ')*2+TR)

            degistir(bas, yanit, denetle)
            hucre(120, 116, 'Önce belgeyi kaydedin', arka=SEC)
            bas('s', 'ctrl')
            hucre(120, 116, 'Kaydedildi', arka=SEC)
            kaydet('duzenle')
            kapat(104, 68, 'Dosyalar')
            bas('backspace')
            sec('FOTO/', True)
            hucre(104, 92, '/ev/FOTO')
            sec('a.png', True)
            hucre(120, 76, 'Görüntüleyici', arka=ODAK)

            def resim(rgb, z):
                def satir(y):
                    s = rgb[(y+152*(z-1))*len(rgb)//(304*z)]
                    return b''.join(s[(x+272*(z-1))*len(s)//(544*z)] for x in range(544))
                hedef = b''.join(satir(y) for y in range(304))
                bekle(f'RAMFB {z}x resim', lambda: alan(kare()[2], 120, 100, 544, 304) == hedef,
                      surec=c.surec)

            resim_adimlari(bas, resim, lambda: kaydet('resim'), False)
            bas('left')
            resim(PNG[2], 1)
        elif ad == 'terminal':
            s = TR+'1234567890'*2+TR
            gir('echo '+s)
            hucre(200, 188, s[:32])
            hucre(200, 204, s[32:])
            for _ in range(2):
                bas('right', 'alt', 'shift')
            hucre(200, 188, s)
            hucre(200, 204, '  ')
            gir('echo echo '+TR)
            hucre(200, 188, 'echo '+TR)
            for i in range(5):
                gir('echo '+str(i))
                hucre(200, 188, str(i))
            bas('pgup')
            hucre(200, 188, s)
            bas('pgdn')
            hucre(200, 188, '4')
            for i in range(3):
                gir('echo '+str(i))
                hucre(200, 188, str(i))
            bas('pgup')
            hucre(200, 188, 'echo '+TR)
            bas('a', 'ctrl')
            hucre(200, 188, 'echo '+TR, arka=SEC)
            bas('c', 'ctrl')
            bas('v', 'ctrl')
            hucre(200, 172, 'echo '+TR)
            bas('ret')
            hucre(200, 188, TR)
            gir('cat /ev/bin/tarih.txt')
            hucre(200, 188, 'gecmis 1002')
            bas('pgup')
            hucre(200, 188, 'gecmis 994')
            kaydet('terminal')
            bas('pgdn')
            hucre(200, 188, 'gecmis 1002')
            gir('calistir /ev/bin/bir.ks')
            hucre(200, 188, 'İş 1')
            bas('c', 'ctrl')
            hucre(200, 188, '^C')
            gir('calistir /ev/bin/yuk.ks')
            hucre(200, 188, 'İş 2')
            bas('tab', 'alt')
            hucre(72, 68, 'Terminal', arka=ODAK)
            gir('calistir /ev/bin/iki.ks', 72, 108)
            hucre(72, 124, 'İş 3')
            bas('f4')
            hucre(104, 140, 'İş 2 calistir /ev/bin/yuk.ks', arka=SEC)
            bas('down')
            hucre(104, 156, 'İş 3 calistir /ev/bin/iki.ks', arka=SEC)
            bas('delete')
            hucre(104, 156, 'Sonlandır? Enter/Esc', arka=SEC)
            bas('esc')
            hucre(104, 156, 'İş 3 calistir', arka=SEC)
            kaydet('izleyici')
            bas('delete')
            hucre(104, 156, 'Sonlandır? Enter/Esc', arka=SEC)
            bas('ret')
            hucre(104, 140, 'İş 2 calistir', arka=SEC)
            hucre(104, 156, '    ')
            kapat(72, 68)
            hucre(72, 124, '^C')
            bas('tab', 'alt')
            hucre(200, 188, 'İş 2')
            bas('c', 'ctrl')
            hucre(200, 188, '^C')
        elif ad == 'ayar':
            bas('f1')
            hucre(104, 92, 'Yazı 1', arka=SEC)
            bas('ret')
            hucre(104, 92, 'Yazı 2', arka=SEC, olcek=2)
            kaydet('ayarlar')
            kapat()
        elif ad == 'pencere':
            k = sayac(q, w, sim['kaf_yonetim'])
            assert k and k % 64 == 0

            def bos():
                n = sayac(q, w, k+136)
                assert 0 < n <= 256
                assert n == struct.unpack('<256Q', bellek(q, w, k+256, 2048)).count(0)
                return n

            ilk = bos()
            tikla(q, 98, 121, 1024, 768)
            hucre(72, 68, 'Terminal', arka=ODAK)
            bas('tab', 'alt')
            hucre(200, 132, 'Terminal', arka=ODAK)
            for no in range(3, 11):
                bas('n', 'ctrl')
                hucre(56+16*no, 44+8*no, 'Terminal', arka=ODAK)
            for i in range(100):
                bas('n', 'ctrl')
                hucre(232, 132, 'Terminal', arka=ODAK)
                if i % 2:
                    tikla(q, 484, 140, 1024, 768)
                else:
                    bas('f4', 'alt')
                hucre(216, 124, 'Terminal', arka=ODAK)
                if i % 10 == 9:
                    assert sayac(q, w, k+136) == ilk
            assert bos() == ilk
            print('10 pencere + 100 tur, boş çerçeve', ilk)
        c.yaz(b'q')
        c.bekle(ISTEM)
    disk = w/'vm/disk.img'
    fat = veri_fat(disk)
    fat.verify_info()
    if ad == 'dosya':
        dogrula(fat)
        assert fat.get('/FOTO/a.png') == PNG[1] and fat.get('/FOTO/b.jpeg') == jpeg()[0]
    elif ad == 'terminal':
        assert fat.get('/BIN/tarih.txt') == tarih
        for i, (dosya, betik) in enumerate(betikler.items(), 1):
            assert fat.get('/BIN/'+dosya) == betik
            assert fat.get(f'/bas{i}.txt') == b'evet'
            assert f'son{i}.txt' not in fat.directory(fat.root)
    elif ad == 'ayar':
        assert fat.get('/AYARLAR/erisim') == b'20\n'
        with kabuk_ac(w/'iki', imaj, True, disk=disk, ek=EK) as (c, q, _):
            c.yaz(b'baslat masaustu oturum\n')
            arm_hazir(c)
            tus(q, 'f1')
            piksel_kahini(w, c, q)[1](104, 92, 'Yazı 2', arka=SEC, olcek=2)
            c.yaz(b'q')
            c.bekle(ISTEM)
    else:
        assert len(set(durum(fat.get('/AYARLAR/masa.dat'), 10))) == 10
    print(ad, 'FAT OK')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('isler', nargs='*', default=['dosya', 'terminal', 'ayar', 'pencere'])
    p.add_argument('--gorsel', type=Path)
    a = p.parse_args()
    for ad in a.isler:
        with TemporaryDirectory(dir='build', prefix='m102-') as tmp:
            kos(Path(tmp).resolve(), Path('build/kem_os.img').resolve(), ad, a.gorsel)
