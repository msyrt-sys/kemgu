"""Aynı girdi, farklı uygulama veya disk. Beklenti metni konuktan bağımsızdır."""
import gorunum139
from hashlib import sha256
import re

from gorunum139 import ODAK, ALT, BEYAZ, SECIM, DIZIN, ON, IPUCU, PASIF, baslik
from bekle import bekle
from dalga12_fat import Fat
from dalga12_kahin import boot
from dalga31_kullanici_kahin import parola_komut
from dalga41_kur_qemu import acilis_konsolu, imaj, veri_yukle
from dalga42_masaustu_kahin import uygulama_hucre, tus_vur
from dalga43_masaustu import baslat, kapat, tikla
from duzenle_kahin import ge_ekran, ge_girdiler
from surec_imaj import kurulu_imaj


def baglam(w):
    nvme, veri = kurulu_imaj(w)
    sata = imaj(w, 'kucuk.img', 32 * 2048)
    # Dalga 43'teki gibi yalnız bu geçici diske bir örnek hesap koy.
    parola = 'deneme137'
    tuz = '0123456789abcdef' * 2
    ozet = sha256((tuz + parola).encode()).hexdigest()
    veri_yukle(w, veri, {
        'is': {'not.txt': b'not'}, 'bos': {},
        'sistem': {'kullanicilar': f'ada:0:0:/ev:{tuz}:{ozet}\n'.encode()},
        'ayarlar': {'sistem.cfg': b'ekran=1280x800\n'},
        '': {ad: (w / ad).read_bytes() for ad in ('masaustu.elf', 'dosyalar.elf')},
    })
    with boot(w, nvme, nvme, sata, acilis='nvme', xhci=False,
              klavye='ps2', gop_coz=(1280, 800), ag_aygitlari=('-nic', 'none')) as (q, p, s):
        c = acilis_konsolu(w, q, p, s)
        parola_komut(c, 'giris ada', parola, b'GIRIS ada\n')
        for dizin, hata in [('/ev', b'HATA var\n'), ('/ram', b'HATA hedef zaten var\n')]:
            c.run(f'yaz {dizin}/a ilk')
            c.run(f'yaz {dizin}/a son', hata)
            c.run(f'cat {dizin}/a', b'ilk\n')
        c.run('duzen us')
        c.vurus('spc', 'ctrl')
        c.run('echo iş', 'iş\n'.encode())
        konum = baslat(c)
        tus_vur(c, 'f1', 'alt')
        tus_vur(c, 'down')
        tus_vur(c, 'ret')
        uygulama_hucre(c, *baslik(2), 'Dosyalar', arka=ODAK)

        def sec(ad, klasor=False):
            on = DIZIN if klasor else ON
            y, _ = uygulama_hucre(c, *gorunum139.dosya(), ad, on=on, satirlar=6)
            tikla(c, 292, y+6)
            uygulama_hucre(c, 280, y, ad, on=BEYAZ, arka=SECIM)
            if klasor:
                tus_vur(c, 'ret')

        sec('IS/', True)
        sec('not.txt')
        tus_vur(c, 'c', 'ctrl')
        uygulama_hucre(c, *gorunum139.durum(), 'Dosya panoda', arka=ALT)
        tus_vur(c, 'backspace')
        sec('BOS/', True)
        tus_vur(c, 'v', 'ctrl')
        uygulama_hucre(c, *gorunum139.durum(), 'İşlem tamamlandı', arka=ALT)
        tus_vur(c, 'backspace')
        uygulama_hucre(c, *gorunum139.dosya(satir=0), '/ev ', arka=ALT)
        if Fat(veri.read()).get('/BOS/not.txt') != b'not':
            raise ValueError('Ctrl+V kopyasının FAT içeriği yanlış')
        sec('IS/', True)
        sec('not.txt')
        tus_vur(c, 'f5')
        uygulama_hucre(c, *gorunum139.istem(), 'Kopyala hedefi:', arka=ALT)
        c.input('/ev/bos/kopya.txt')
        uygulama_hucre(c, *gorunum139.durum(), 'İşlem tamamlandı', arka=ALT)
        tus_vur(c, 'f7')
        uygulama_hucre(c, *gorunum139.dosya(satir=0), 'Çöp kutusu', arka=ALT)
        tus_vur(c, 'f7')
        tus_vur(c, 'f4')
        uygulama_hucre(c, *gorunum139.istem(), 'Yeni klasör:', arka=ALT)
        tus_vur(c, 'esc')
        tus_vur(c, 'f4', 'alt')
        for ad in ('US', 'TR-F', 'TR-Q'):
            tus_vur(c, 'spc', 'ctrl', 'alt')
            uygulama_hucre(c, 1112, 784, ad, on=IPUCU, arka=ALT)
        for tuslar in [('meta_l',), ('ctrl', 'alt')]:
            tus_vur(c, 'l', *tuslar)
            uygulama_hucre(c, 32, 32, 'Masaüstü kilitli', arka=PASIF)
            uygulama_hucre(c, 32, 112, 'TR-Q  Büyük harf kapalı', arka=PASIF)
            uygulama_hucre(c, 32, 128, 'Parolanı unuttuysan yöneticine başvur', arka=PASIF)
            c.input(parola)
            uygulama_hucre(c, *baslik(), 'Terminal 1', arka=ODAK)

        def menu(ad, sayi, y):
            tus_vur(c, 'f1', 'alt')
            for _ in range(sayi):
                tus_vur(c, 'down')
            uygulama_hucre(c, 20, y, ad, on=BEYAZ, arka=SECIM)
            tus_vur(c, 'ret')

        # Menü son seçimi korur. Dosyalar sonrası Ayarlar, izleyici ve çıkış.
        menu('Ayarlar', 3, 559)
        uygulama_hucre(c, *gorunum139.ayar(2, 4), 'UTC farkı')
        tikla(c, 144, 277)
        c.vurus('4', 'shift')
        c.input('03:00')
        uygulama_hucre(c, *gorunum139.ayar(2, 4, deger=True), '180 dk', on=BEYAZ, arka=SECIM)
        tus_vur(c, 'f4', 'alt')
        menu('Görev yöneticisi', 2, 611)
        uygulama_hucre(c, *gorunum139.durum(), 'Süreçler', arka=ALT)
        tus_vur(c, 'f4', 'alt')
        menu('Masaüstünden çık', 5, 747)
        kapat(c, konum, esc=False)
        c.run('cat /ev/bos/not.txt', b'not\n')
        c.run('cat /ev/bos/kopya.txt', b'not\n')
        print('Ctrl+V ve F5 kopyaları okundu, UTC +180, süreçler, Masaüstünden çık → kabuk')

        # Kabuk uygulamasının tam ekran kipinde F7'nin diske etkisini ölç.
        bas = len(c.expected)
        c.input('baslat /ev/dosyalar.elf /ev')
        ge_ekran(c, '/ev', ge_girdiler(veri, '/'), 0)
        c.vurus('f7')
        c.input('yeni')

        def dizin():
            try:
                fat = Fat(veri.read())
            except AssertionError as hata:
                # Konuk iki FAT kopyasını sırayla yazar; arada okunan görüntü farklıdır. Kalıcı fark süre sonunda düşürür.
                if str(hata) != 'FAT kopyaları farklı':
                    raise
                return False
            return any(ad.lower() == 'yeni' and kayit[2]
                       for ad, kayit in fat.directory(fat.root).items())

        bekle('F7 ile FAT dizini', dizin, sure=15, surec=p)
        c.vurus('q')
        c.expected = bekle('Dosyalar çıkışı', c.output, lambda b: re.fullmatch(
            rb'\[dosyalar\.elf pid=\d+ cikis=0\]\nKABUK_HAZIR\n', b[bas:]), surec=p)
        c.run('cd /ev/yeni')
        c.shutdown()
    print('Bağlam OK · iki yaz hatası ve içerik, iki kilit, iki düzen geçişi, F4 ve iki F7')
