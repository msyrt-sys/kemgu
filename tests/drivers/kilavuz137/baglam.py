"""Aynı girdi, farklı uygulama veya disk. Beklenti metni konuktan bağımsızdır."""
from hashlib import sha256
import re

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
        uygulama_hucre(c, 120, 104, 'Dosyalar', arka=0x2a6099)

        def sec(ad, klasor=False):
            on = 0x55ffff if klasor else 0xe6eef5
            y, _ = uygulama_hucre(c, 280, 176, ad, on=on, satirlar=6)
            tikla(c, 292, y+6)
            uygulama_hucre(c, 280, y, ad, on=0xffffff, arka=0x2563eb)
            if klasor:
                tus_vur(c, 'ret')

        sec('IS/', True)
        sec('not.txt')
        tus_vur(c, 'c', 'ctrl')
        uygulama_hucre(c, 120, 608, 'Dosya panoda', arka=0x223249)
        tus_vur(c, 'backspace')
        sec('BOS/', True)
        tus_vur(c, 'v', 'ctrl')
        uygulama_hucre(c, 120, 608, 'İşlem tamamlandı', arka=0x223249)
        tus_vur(c, 'backspace')
        uygulama_hucre(c, 280, 160, '/ev ', arka=0x223249)
        if Fat(veri.read()).get('/BOS/not.txt') != b'not':
            raise ValueError('Ctrl+V kopyasının FAT içeriği yanlış')
        sec('IS/', True)
        sec('not.txt')
        tus_vur(c, 'f5')
        uygulama_hucre(c, 120, 136, 'Kopyala hedefi:', arka=0x223249)
        c.input('/ev/bos/kopya.txt')
        uygulama_hucre(c, 120, 608, 'İşlem tamamlandı', arka=0x223249)
        tus_vur(c, 'f7')
        uygulama_hucre(c, 280, 160, 'Çöp kutusu', arka=0x223249)
        tus_vur(c, 'f7')
        tus_vur(c, 'f4')
        uygulama_hucre(c, 120, 136, 'Yeni klasör:', arka=0x223249)
        tus_vur(c, 'esc')
        tus_vur(c, 'f4', 'alt')
        for ad in ('US', 'TR-F', 'TR-Q'):
            tus_vur(c, 'spc', 'ctrl', 'alt')
            uygulama_hucre(c, 1112, 784, ad, on=0x9eb6d0, arka=0x223249)
        for tuslar in [('meta_l',), ('ctrl', 'alt')]:
            tus_vur(c, 'l', *tuslar)
            uygulama_hucre(c, 32, 32, 'Masaüstü kilitli', arka=0x384c65)
            uygulama_hucre(c, 32, 112, 'TR-Q  Büyük harf kapalı', arka=0x384c65)
            uygulama_hucre(c, 32, 128, 'Parolanı unuttuysan yöneticine başvur', arka=0x384c65)
            c.input(parola)
            uygulama_hucre(c, 104, 72, 'Terminal 1', arka=0x2a6099)

        def menu(ad, sayi, y):
            tus_vur(c, 'f1', 'alt')
            for _ in range(sayi):
                tus_vur(c, 'down')
            uygulama_hucre(c, 20, y, ad, on=0xffffff, arka=0x2563eb)
            tus_vur(c, 'ret')

        # Menü son seçimi korur. Dosyalar sonrası Ayarlar, izleyici ve çıkış.
        menu('Ayarlar', 3, 559)
        uygulama_hucre(c, 128, 270, 'UTC farkı')
        tikla(c, 144, 277)
        c.vurus('4', 'shift')
        c.input('03:00')
        uygulama_hucre(c, 360, 270, '180 dk', on=0xffffff, arka=0x2563eb)
        tus_vur(c, 'f4', 'alt')
        menu('Görev yöneticisi', 2, 611)
        uygulama_hucre(c, 120, 608, 'Süreçler', arka=0x223249)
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
            fat = Fat(veri.read())
            return any(ad.lower() == 'yeni' and kayit[2]
                       for ad, kayit in fat.directory(fat.root).items())

        bekle('F7 ile FAT dizini', dizin, sure=15, surec=p)
        c.vurus('q')
        c.expected = bekle('Dosyalar çıkışı', c.output, lambda b: re.fullmatch(
            rb'\[dosyalar\.elf pid=\d+ cikis=0\]\nKABUK_HAZIR\n', b[bas:]), surec=p)
        c.run('cd /ev/yeni')
        c.shutdown()
    print('Bağlam OK · iki yaz hatası ve içerik, iki kilit, iki düzen geçişi, F4 ve iki F7')
