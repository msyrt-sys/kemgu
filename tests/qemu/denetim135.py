"""Konuğun bildirdiği yerleşimi bağımsız PSF rasteri ve GOP ile doğrula."""
from PIL import Image
from kosucu.masa120 import ciz, liste

from gorunum139 import ON, IC, ALT, ODAK, ARAC, KAPAT, BEYAZ, SECIM, IPUCU, CIZGI, KISAYOL
BASLIK = dict(terminal='Terminal 1', dosyalar='Dosyalar', duzenle='Düzenle',
              resim='Görüntüleyici', hata='Görüntüleyici', ayarlar='Ayarlar',
              gorev='Görev yöneticisi')


def parlaklik(rgb):
    def dogrusal(v):
        return v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4
    return .05+sum(w*dogrusal(v/255) for w, v in zip((.2126, .7152, .0722), rgb))


def denetle(im, ad, alan, oran, dar=False, zorla=False):
    g, h = im.size
    sorun = []
    oranlar = []

    def kontrol(kosul, kod):
        if not kosul:
            sorun.append(kod)

    def oku(x, y, s, arka=None, on=ON):
        w = 8*len(s)
        kutu = im.crop(tuple(v*oran for v in (x, y, x+w, y+16)))
        if arka is None:
            arka = int.from_bytes(bytes(kutu.getpixel((0, 0))), 'big')
        sablon = Image.frombytes('RGB', (w, 16), ciz(s, arka, on))
        if oran > 1:
            sablon = sablon.resize(kutu.size, Image.Resampling.NEAREST)
        if kutu.tobytes() != sablon.tobytes():
            return False
        l = [parlaklik(renk) for _, renk in kutu.getcolors()]
        oranlar.append(max(l)/min(l))
        return True

    def renk(x, y, w, b, kod):
        parca = im.crop(tuple(i*oran for i in (x, y, x+w, y+b)))
        return parca.tobytes() == kod.to_bytes(3, 'big')*(w*b*oran**2)

    def maske(x, y, w, veri):
        parca = im.crop(tuple(i*oran for i in (x, y, x+w, y+16)))
        sablon = Image.frombytes('RGB', (w, 16), veri)
        return parca.tobytes() == sablon.resize(parca.size, Image.Resampling.NEAREST).tobytes()

    beyaz, secim, ipucu, cizgi = BEYAZ, SECIM, IPUCU, CIZGI
    kontrol(oran in (1, 2) and (zorla or oran == (2 if g >= 1920 else 1)), 'ölçek')
    if (not alan or alan[0] >= 80) and (ad != 'menu' or h//oran >= 496):
        kontrol(oku(16, 48, 'Terminal', 0x102032) and oku(16, 120, 'Merhaba', 0x102335),
                'simge-örtüşme')
    en = g//oran
    sat = (h//oran-16)//16*16
    kontrol(oku(8, sat, ' KEMGU', secim, beyaz), 'menü-düğmesi')
    kontrol(oku((en-168)//8*8, sat, 'TR-Q', ALT, ipucu), 'klavye')
    if not alan or en >= 624:
        kontrol(oku((en-368)//8*8, sat, 'Disk', ALT, ipucu) and
                oku((en-272)//8*8, sat, 'Bellek', ALT, ipucu), 'göstergeler')
    saat = (en-72)//8*8
    kontrol(all(any(oku(saat+i*8, sat, k, ALT) for k in (':' if i in (2, 5) else '0123456789-'))
                for i in range(8)), 'saat')
    if ad == 'menu':
        ust = h//oran-24-8-318
        kontrol(any(oku(20, j+5, 'Terminal', secim, beyaz) and
                    renk(8, j+286, 200, 1, cizgi) and
                    oku(20, j+297, 'Masaüstünden çık', 0x101720, 0xf98d8d)
                    for j in (ust, ust-h//oran%16)), 'menü')
    if ad in BASLIK:
        x, y, w, b, sut, satir, olcek = alan
        kontrol((w, b) == (256, 216) if dar else w*oran*100 >= g*55 and b*oran*100 >= h*60, 'boyut')
        kontrol(0 <= x*oran <= g-w*oran and 0 <= y*oran <= h-(b+24)*oran, 'sınır')
        kontrol(oku(x+8, y+8, BASLIK[ad]), 'başlık')
        kontrol(renk(x+w-26, y+3, 22, 1, KAPAT) and
                renk(x+w-26, y+24, 22, 1, KAPAT), 'kapat')
        sx, sy = x+8, y+64
        kontrol(min(w-8-sut*8*olcek, b-64-satir*16*olcek) >= 8, 'iç-boşluk')
        kontrol(sut*8*olcek+8 <= w and 64+satir*16*olcek <= b and olcek == 1, 'içerik-taşma')
        arac = dict(terminal='Kopyala Ctrl+C|Yapıştır Ctrl+V|Geçmiş PgUp',
                    dosyalar='Yardım F1|Aç Enter|Kopyala Ctrl+C|Yapıştır Ctrl+V|Görünüm F2|Ara Ctrl+F|Dizin F4|Kopya F5|Taşı F6|Çöp F7',
                    duzenle='Kaydet Ctrl+S|Bul Ctrl+F|Geri al Ctrl+Z',
                    resim='Yaklaştır +|Sığdır 0|Önceki Sol|Sonraki Sağ',
                    ayarlar='Ağ F1|Tema F3|Arayüz F10|Seç Enter',
                    gorev='Süre F2|Çekirdek F3|Sonlandır Del')
        if ad != 'hata' or not dar:
            etiketler = arac['resim' if ad == 'hata' else ad].split('|')
            ipuclu = sum(22+len(a)*8 for a in etiketler)+10 <= w
            sol = sx
            for i, etiket in enumerate(etiketler):
                isim, tus = etiket.rsplit(' ', 1)
                gen = 16+8*len(etiket if ipuclu else isim)
                if sol+gen > x+w-8:
                    kontrol(sol >= x+w-8 or renk(sol, y+36, x+w-8-sol, 1, IC), 'yarım-araç')
                    break
                kontrol(renk(sol, y+36, gen, 1, cizgi) and renk(sol, y+59, gen, 1, cizgi) and
                        oku(sol+8, y+40, isim, ARAC, beyaz), 'araç')
                if ipuclu:
                    kontrol(oku(sol+16+8*len(isim), y+40, tus, ARAC, KISAYOL), 'kısayol')
                elif ad == 'dosyalar' and i == 0:
                    kontrol(oku(sol+8, y+40, isim, ARAC, beyaz), 'kısayol')
                sol += gen+6
        durum = dict(terminal='Kabuk', duzenle='/ev/is/not.txt', dosyalar='12 öğe',
                     resim='Görüntüleyici', ayarlar='Sistem ayarları', gorev='Süreçler')
        if ad in durum:
            alt = y+b-24 if ad in ('resim', 'terminal') else sy+(satir-1)*16
            kontrol(oku(sx, alt, durum[ad], ALT), 'durum')
        kontrol(oku(80, sat, BASLIK[ad], ODAK), 'görev-düğmesi')
        if ad == 'terminal':
            if not dar:
                kontrol(sut >= min(80, (en-16)//8) and
                        satir >= min(24, (h//oran//16*16-24-88)//16), '80×24')
            yazi = '30  İstanbul ölçüm günlüğü  calistir /ev/deney.elf'
            if dar:
                kontrol(oku(sx, sy+(satir-3)*16, yazi[:26], IC) and
                        oku(sx, sy+(satir-2)*16, 'calistir /ev/deney.elf', IC), 'kelime')
            else:
                kontrol(any(oku(sx, sy+j*16, yazi, IC) for j in range(satir)), 'kelime')
            saty = sy+min(30, satir-1)*16
            kontrol(renk(sx+16, saty+1, 8, 15, ON) and renk(sx+16, saty, w-32, 1, cizgi), 'imleç')
            kontrol(maske(sx+(sut-14)*8, saty, 112,
                          bytes.fromhex('829ab5')*112+ciz('Enter: komut  ', IC, ipucu)[336:]), 'ipucu')
        if ad == 'dosyalar':
            ayir = sx+(160 if sut >= 48 else 80)
            kontrol(oku(ayir, sy+16, 'not.txt', secim, beyaz), 'dosya')
            kontrol(renk(ayir-1, sy, 1, 16*(satir-1), cizgi), 'ayraç')
            if not dar:
                kontrol(oku(ayir, sy+12*16, 'kayit10.txt', IC), '12-dosya')
        if ad == 'duzenle':
            belge = '1  Güneş doğarken kıyıdaki ışık değişiyor.'
            kontrol(oku(sx+64, sy, belge[:sut-9], IC), 'belge')
            kontrol(oku(sx, sy, '1', ALT, ipucu) and renk(sx+40, sy, 1, 16, cizgi), 'numara')
        if ad == 'resim':
            kontrol(im.crop(tuple(v*oran for v in (sx, sy, x+w-8, y+b-32))).getcolors(512) is None, 'fotoğraf')
        if ad == 'hata':
            gen = min(w-16, 384)
            dx, dy = x+(w-gen)//2, y+(b-148)//2
            def hata(i, metin):
                return oku(dx+16, dy+i, metin, 0x2b1a20, 0xffe4e6)
            kontrol(renk(dx, dy, gen, 2, 0xef6868) and hata(12, 'Hata') and
                    (hata(36, 'Resim açılamadı: bozuk') and hata(52, 'veya uyumsuz') if dar
                     else hata(36, 'Resim açılamadı: bozuk veya uyumsuz')) and
                    hata(72, 'Başka bir resim seçin.') and
                    oku(dx+gen-92, dy+116, 'Kapat', ARAC, beyaz), 'hata')
        if ad == 'gorev':
            kontrol(maske(sx, sy+32, 192, liste()), 'süreçler')
            if dar:
                kontrol(renk(sx+20*8, sy+16, 80, 16, IC) and
                        renk(sx+24*8, sy+32, 48, 15, IC), 'sayaç')
        if ad == 'ayarlar':
            kontrol(oku(sx+min(30, sut//2)*8, sy+28, 'Normal  F3', IC), 'tema')
            kontrol(renk(sx, sy, 3, 24, beyaz) and oku(sx+8, sy+4, 'Yazı', secim, beyaz) and
                    renk(sx, sy+77, w-16, 1, cizgi), 'seçim')
    else:
        kontrol(not alan, 'fazla-pencere')
    kontrast = min(oranlar, default=0)
    kontrol(kontrast >= 4.5, 'kontrast')
    return sorun, kontrast
