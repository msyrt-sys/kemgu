"""Aynı girdi, farklı uygulama veya disk. Beklenti metni konuktan bağımsızdır."""
from hashlib import sha256
import re

from bekle import bekle
from dalga12_fat import Fat
from dalga12_kahin import boot
from dalga31_kullanici_kahin import parola_komut
from dalga41_kur_qemu import acilis_konsolu, imaj, veri_yukle
from dalga42_masaustu_kahin import uygulama_hucre, tus_vur
from dalga43_masaustu import baslat, kapat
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
        'sistem': {'kullanicilar': f'ada:0:0:/ev:{tuz}:{ozet}\n'.encode()},
        'ayarlar': {'sistem.cfg': b'ekran=1280x800\n'},
        '': {ad: (w / ad).read_bytes() for ad in ('masaustu.elf', 'dosyalar.elf')},
    })
    with boot(w, nvme, nvme, sata, acilis='nvme', xhci=False,
              klavye='ps2', ag_aygitlari=('-nic', 'none')) as (q, p, s):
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
        uygulama_hucre(c, 88, 76, 'Dosyalar', arka=0x326fb2)
        tus_vur(c, 'f7')
        uygulama_hucre(c, 168, 100, 'Çöp kutusu', arka=0x223249)
        tus_vur(c, 'f7')
        tus_vur(c, 'f4')
        uygulama_hucre(c, 88, 212, 'Yeni klasör:', arka=0x223249)
        tus_vur(c, 'esc')
        tus_vur(c, 'f4', 'alt')
        for ad in ('US', 'TR-F', 'TR-Q'):
            tus_vur(c, 'spc', 'ctrl', 'alt')
            uygulama_hucre(c, 1112, 784, ad, arka=0x223249)
        for tuslar in [('meta_l',), ('ctrl', 'alt')]:
            tus_vur(c, 'l', *tuslar)
            uygulama_hucre(c, 32, 32, 'Masaüstü kilitli', arka=0x384c65)
            c.input(parola)
            uygulama_hucre(c, 72, 68, 'Terminal 1', arka=0x326fb2)
        kapat(c, konum)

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
