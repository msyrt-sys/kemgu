"""Konuğun bildirdiği yerleşimi bağımsız PSF rasteri ve GOP ile doğrula."""
from PIL import Image
from kosucu.masa120 import ciz

ON, IC, ALT = 0xe6eef5, 0x17283b, 0x223249
BASLIK = dict(terminal='Terminal 1', dosyalar='Dosyalar', duzenle='Düzenle',
              resim='Görüntüleyici', hata='Görüntüleyici', ayarlar='Ayarlar',
              gorev='Görev yöneticisi')


def parlaklik(rgb):
    def dogrusal(v):
        return v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4
    return .05+sum(w*dogrusal(v/255) for w, v in zip((.2126, .7152, .0722), rgb))


def denetle(im, ad, alan, oran):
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

    kontrol(oran >= (2 if g >= 1920 else 1), 'ölçek')
    kontrol(oku(16, 56, 'Terminal', 0x102032) and oku(16, 128, 'Merhaba', 0x102335),
            'simge-örtüşme')
    sat = (h//oran-16)//16*16
    kontrol(oku(8, sat, ' KEMGU', 0x384c65), 'menü-düğmesi')
    kontrol(oku((g//oran-168)//8*8, sat, 'TR-Q', ALT), 'klavye')
    kontrol(oku((g//oran-368)//8*8, sat, 'Disk', ALT) and
            oku((g//oran-272)//8*8, sat, 'Bellek', ALT), 'göstergeler')
    saat = (g//oran-72)//8*8
    kontrol(all(any(oku(saat+i*8, sat, k, ALT) for k in (':' if i in (2, 5) else '0123456789-'))
                for i in range(8)), 'saat')
    if ad == 'menu':
        kontrol(any(oku(8, j, ' Terminal') for j in range(sat-32, 0, -16)), 'menü')
    if ad in BASLIK:
        x, y, w, b, sut, satir, olcek = alan
        kontrol(w*oran*100 >= g*55 and b*oran*100 >= h*60, 'boyut')
        kontrol(0 <= x*oran <= g-w*oran and 0 <= y*oran <= h-(b+24)*oran, 'sınır')
        ust = next((v for v in range(1, 13) if oku(x+8, y+v, BASLIK[ad])), 0)
        kontrol(ust > 0, 'başlık')
        eski = ust == 4
        dy = 28 if eski else 64
        sx, sy = x+8, y+dy
        kontrol(min(ust, dy-(24 if eski else 56), w-8-sut*8*olcek,
                    b-dy-satir*16*olcek)*oran >= 8, 'iç-boşluk')
        kontrol((sut*8*olcek+8 <= w and dy+satir*16*olcek <= b), 'içerik-taşma')
        if not eski:
            arac = dict(terminal='Ctrl+C Kopyala   Ctrl+V Yapıştır   PgUp Geçmiş',
                        dosyalar='F1 Yardım   Enter Aç   F2 Görünüm   Ctrl+F Ara',
                        duzenle='Ctrl+S Kaydet   Ctrl+F Bul   Ctrl+Z Geri al',
                        resim='+ Yakınlaştır   0 Sığdır   Oklar Önceki / Sonraki',
                        ayarlar='F1 Ağ   F3 Tema   F10 Arayüz   Enter Seç',
                        gorev='F2 Süre   F3 Çekirdek   Delete Sonlandır')
            kontrol(oku(sx, y+40, arac['resim' if ad == 'hata' else ad], ALT), 'araç')
            durum = dict(terminal='Kabuk   |   Enter Çalıştır', duzenle='/ev/is/not.txt',
                         resim='Görüntüleyici   |   Alt+F4 Kapat', ayarlar='Açılış ayarları F12',
                         gorev='Süreç seçin, Delete ile sonlandırın')
            if ad in durum:
                kontrol(oku(sx, y+b-24, durum[ad], ALT), 'durum')
            dugme = 'Görev yönetic…' if ad == 'gorev' else BASLIK[ad]
            kontrol(oku(80, sat, dugme, 0x2a6099), 'görev-düğmesi')
        if ad == 'terminal':
            kontrol(sut >= 80 and satir >= 24, '80×24')
            kontrol(any(oku(sx, sy+j*16, '30  İstanbul ölçüm günlüğü  calistir /ev/deney.elf', IC)
                        for j in range(satir)), 'kelime')
        if ad == 'dosyalar':
            kontrol(oku(sx+80, sy+16, 'not.txt', IC), 'dosya')
            kontrol(oku(sx+80, sy+12*16, 'kayit10.txt', IC), '12-dosya')
            kontrol(oku(sx, sy+(satir-1)*16, 'F4 Dizin F5 Kopya F6 Taşı F7 Çöp', ALT), 'kısayol')
        if ad == 'duzenle':
            kontrol(oku(sx+8, sy, '1  Güneş doğarken kıyıdaki ışık değişiyor.', IC), 'belge')
        if ad == 'resim':
            kontrol(im.crop(tuple(v*oran for v in (sx, sy, x+w-8, y+b-32))).getcolors(512) is None, 'fotoğraf')
        if ad == 'hata':
            kontrol(oku(sx, sy if eski else y+b-24, 'Resim açılamadı: bozuk veya uyumsuz'), 'hata')
        if ad == 'gorev':
            kontrol(oku(sx, sy+32, 'PID   Durum Dilim  Surec', IC), 'süreçler')
        if ad == 'ayarlar':
            kontrol(oku(sx, sy+16, 'Normal tema F3', IC), 'tema')
    else:
        kontrol(not alan, 'fazla-pencere')
    kontrast = min(oranlar, default=0)
    kontrol(kontrast >= 4.5, 'kontrast')
    return sorun, kontrast
