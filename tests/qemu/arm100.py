"""RAMFB'de altı uygulama, kirli belge, çöp ve ikinci resim biçimi."""
from functools import partial
from pathlib import Path
import subprocess
import sys

import ramfb_eski
from tempfile import TemporaryDirectory

from arm_kabuk_parite import ISTEM
from arm_ramfb_kahin import kabuk_ac
from bekle import bekle
from dalga43_arm import EK, piksel_kahini, tus, veri_fat
from kabul89 import AD, ODAK, SEC, TR, fikstur, senaryo, yaz
from masa100 import jpeg
from masa_ozet import arm_hazir
from masa_temel import alan, dogrula


def kos(w):
    boy = (1024, 768)
    dosyalar = fikstur(*boy)
    veri, gri = jpeg()
    dosyalar['ek'] = {'ton.jpeg': veri, 'not.txt': b'eski'}
    with kabuk_ac(w/'vm', ramfb_eski.imaj().resolve(), True,
                  dosyalar=dosyalar, ek=EK) as (c, q, _):
        c.yaz(b'baslat masaustu oturum\n')
        assert arm_hazir(c)[0] == b'MASAUSTU HAZIR 1024x768'
        kare, hucre = piksel_kahini(w, c, q)
        bas = partial(tus, q)

        def ac(ad):
            bas({'Dosyalar': 'f2', 'Ayarlar': 'f1', 'Görev yöneticisi': 'f4'}[ad])

        # Dalga 89'un PNG, arama, ayar ve salt okunur sayaç kanıtlarını koru.
        senaryo(bas, hucre, kare, boy, True, ac)
        yaz(bas, 'echo '+TR)
        bas('ret')
        hucre(200, 188, TR)
        ac('Dosyalar')
        hucre(104, 68, 'Dosyalar', arka=ODAK)

        def bul(ad):
            bas('f', 'ctrl')
            hucre(104, 108, 'Ara ')
            aranan = ad.rstrip('/')
            yaz(bas, aranan, lambda s: hucre(104, 108, 'Ara '+s))
            bas('ret')
            hucre(104, 108, '1 sonuç  '+aranan)
            hucre(104, 124, ad, arka=SEC)

        bul('EK/')
        bas('ret')
        hucre(104, 92, '/ev/EK')
        bul('not.txt')
        bas('ret')
        hucre(120, 100, 'eski')
        yaz(bas, TR)
        hucre(120, 100, TR+'eski')
        bas('f4', 'alt')
        hucre(120, 116, 'Önce belgeyi kaydedin', arka=SEC)
        bas('s', 'ctrl')
        hucre(120, 116, 'Kaydedildi', arka=SEC)
        bas('f4', 'alt')
        hucre(104, 68, 'Dosyalar', arka=ODAK)
        bas('delete')
        hucre(104, 108, 'Çöpe taşı? Enter/Esc')
        bas('ret')
        hucre(104, 108, 'İşlem tamamlandı')
        bas('f7')
        hucre(104, 124, '/ev/EK/not.txt', arka=SEC)
        bas('f8')
        hucre(104, 108, 'Geri alındı')
        bas('f7')
        bul('ton.jpeg')
        bas('ret')
        hucre(120, 76, 'Görüntüleyici', arka=ODAK)
        # Dört eşit ton tüm iç alanı kaplar. Son satırı da karşılaştır.
        hedef = b''.join(renk*(544//len(gri[0])) for renk in gri[0])*304
        gercek = bekle('RAMFB JPEG', lambda: alan(kare()[2], 120, 100, 544, 304, boy[0]),
                       lambda v: v == hedef, surec=c.surec)
        dogrula('ton.jpeg', gercek, hedef)
        for ad, x, y in [('Dosyalar', 104, 68), ('Terminal', 200, 132)]:
            bas('f4', 'alt')
            hucre(x, y, ad, arka=ODAK)
        for _ in range(100):
            bas('n', 'ctrl')
            hucre(104, 68, 'Terminal', arka=ODAK)
            bas('f4', 'alt')
            hucre(200, 132, 'Terminal', arka=ODAK)
        print('RAMFB 100 aç/kapat OK')
        # Ağ aygıtı yok. İlk turda açılan ayrıntı kipinde boş sayacı da oku.
        ac('Görev yöneticisi')
        hucre(104, 108, 'Ağ bayt 0 ')
        bas('f4', 'alt')
        ac('Ayarlar')
        # İlk turda başarısız duvar seçimi üçüncü satırda kalmıştı.
        bas('up')
        bas('up')
        hucre(104, 92, 'Yazı 1', arka=SEC)
        bas('ret')
        hucre(104, 92, 'Yazı 2', arka=SEC, olcek=2)
        bas('f4', 'alt')
        hucre(200, 132, 'Terminal', arka=ODAK)
        c.yaz(b'q')
        c.bekle(ISTEM)
    disk = w/'vm'/'disk.img'
    fat = veri_fat(disk)
    fat.verify_info()
    assert fat.get('/'+AD) == (TR+'not').encode()
    assert fat.get('/EK/not.txt') == (TR+'eski').encode()
    assert fat.get('/EK/ton.jpeg') == veri
    assert fat.get('/AYARLAR/erisim') == b'20\n'
    print('RAMFB iki kayıt, uyarı, çöp, kurtarma ve JPEG OK')
    with kabuk_ac(w/'ikinci', ramfb_eski.imaj().resolve(), True,
                  disk=disk, ek=EK) as (c, q, _):
        c.yaz(b'baslat masaustu oturum\n')
        assert arm_hazir(c)[0] == b'MASAUSTU HAZIR 1024x768'
        _, hucre = piksel_kahini(w, c, q)
        tus(q, 'f1')
        hucre(104, 92, 'Yazı 2', arka=SEC, olcek=2)
        c.yaz(b'q')
        c.bekle(ISTEM)
        print('RAMFB 2× yazı yeniden açılışta OK')


if __name__ == '__main__':
    # Önce üretim imajı. Kısa kapıları geniş takıma yeniden kaydetmeden
    # aynı ELF senaryolarını çalıştır. Ortak dosya ve pencere adımları 102'de.
    for betik, *args in [
            ('masa103.py', 'build/codegen', 'klavye', 'izle'),
            ('oturum104.py', 'build/codegen', 'giris', 'ekran'),
            ('masa102.py', 'dosya', 'terminal', 'ayar', 'pencere')]:
        subprocess.run([sys.executable, '-B', '-u', Path(__file__).with_name(betik), *args], check=True)
    with TemporaryDirectory(dir='build', prefix='a100-') as tmp:
        kos(Path(tmp).resolve())
