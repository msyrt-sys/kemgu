"""Aynı sağlam metin ve tek değişimli kopyalar. Kaynak dosyaya yazmaz."""
from yardim285 import MASA, REHBER, oku
from soz285 import dogrula

# Her üçlüde önce doğrudan hata, ardından iki daha dar ayrım.
BOZMALAR = {
    'tuş': [('<kbd>Alt+Sol', '<kbd>Alt+Sağ'), ('<kbd>Ctrl+F', '<kbd>Ctrl+G'),
            ('<kbd>Super+F1', '<kbd>Super+F2')],
    'komut': [('ag durum', 'ag sayac'), ('cat yok', 'cat not'), ('giris yon', 'giris ada')],
    'yardım': [('term_satir(t,"Seri kabukta', 'term_satir(t,"Grafik kabukta'),
               ('Oturum kılavuzu\nSeri', 'Oturum kılavuzu\nGrafik'),
               ('Ctrl+C Kopyala   Ctrl+V Yapıştır', 'Ctrl+C Kopyala   Ctrl+Y Yapıştır')],
    'bağ': [('#ag"', '#yok"'), ('#kabuk"', '#ilk"'), ('id="sorun"', 'id="ag"')],
    'yanıt': [('HATA var', 'HATA hedef zaten var'), ('<samp>/ev', '<samp>/ram'),
              ('HATA bulunamadi', 'HATA dosya yok')],
    'arama': [('<samp>pusula', '<samp>yıldız'), ('Pusula sözcüğünü', 'Yıldız sözcüğünü'),
              ('QEMU penceresi', 'Pusula penceresi')],
}


def olc():
    html, kaynak = oku(REHBER), oku(MASA)
    dogrula(html, kaynak)
    toplam = 0
    for ad, dizi in BOZMALAR.items():
        metin = kaynak if ad == 'yardım' else html
        ret = []
        for eski, yeni in dizi:
            if metin.count(eski) != 1 or eski == yeni:
                raise ValueError('Bozma tek değil ' + eski)
            bozuk = metin.replace(eski, yeni)
            try:
                if ad == 'yardım':
                    dogrula(html, bozuk)
                else:
                    dogrula(bozuk, kaynak)
            except ValueError:
                ret.append(eski)
        toplam += len(ret)
        if len(ret) != len(dizi):
            raise AssertionError((ad, 'Kaçan bozma', [x for x, _ in dizi if x not in ret]))
    # Tur karşılaştırmasından ayrı olarak son komutu ve dağıtıcıyı tek tek boz.
    for eski, yeni in [('calistir ssh indir', 'calistir ssh al'), ('term_ad_mi(s,bas_ad,i,"ls")',
                                                               'term_ad_mi(s,bas_ad,i,"dizin")')]:
        if eski not in kaynak:
            raise ValueError('Terminal bozma noktası yok')
        try:
            dogrula(html, kaynak.replace(eski, yeni, 1))
        except ValueError as hata:
            if 'Terminal listesi' not in str(hata):
                raise
        else:
            raise AssertionError('Terminal listesi bozuldu ama kabul edildi')
    print('TERMINAL285 2/2')
    return toplam


if __name__ == '__main__':
    print('BOZ285', olc(), '/', sum(map(len, BOZMALAR.values())))
