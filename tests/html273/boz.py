"""Kural bozulduğunda gerçek masaüstü son olaya ulaşıp beklenen retleri vermeli."""
from kapi import KITAPLAR, KAYNAK, degis, kos, oku


def boz():
    s = oku(KAYNAK)
    sayfa = '(*w).belge=metin_sayfa(b,capalar);'
    kitap = 'kitap'+str(list(KITAPLAR).index('fft.html'))
    for eski, yeni in [
        (sayfa, sayfa+' eğer kag_esit(url,"/ev/is/fft.html") { (*w).belge.baslik=""; }'),
        ('boy>(BELGE_SINIRI olarak tam64) veya boy>a.kalan', 'boy>1048576 veya boy>a.kalan'),
        ('t.web.hedef=a.bas;', 't.web.hedef=0;'),
        ('(w.bas+w.konum)%WEB_GECMIS,w.kaydir', '(w.bas+w.konum)%WEB_GECMIS,0'),
        ('web_bul(t,sis_dize(t.web.aranan))', 'web_bul(t,"zz")'),
        ('eğer akis.dolu {', 'eğer yanlış {'),
        ('liste[kat-1]>0 ve pay>=8', 'liste[kat-1]>0'),
        ('a.baslik*HTML_BASLIK', '0*HTML_BASLIK'),
        ('eğer a.adres>0 { bag=no;', 'eğer a.adres<0 { bag=no;'),
        # Sayacı durdurmak, kapanışsız listede uzun numaraları da gizler.
        ('dizi_ekle(v,46 olarak dtam8)', 'dizi_ekle(v,41 olarak dtam8)'),
        ('dizi_ekle(v,124 olarak dtam8)', 'dizi_ekle(v,33 olarak dtam8)'),
    ]:
        s = degis(s, eski, yeni)
    try:
        kos(s, None)
    except AssertionError as hata:
        beklenen = ['icerik', 'html', 'bag', 'liste', 'tablo', 'son', 'capa', 'geri',
                    'ileri', 'fare', 'f3', 'yogun', 'dar', kitap]
        assert hata.args == (beklenen,), hata
        print('KIRMIZI', hata)
    else:
        raise AssertionError('Bozuk ürün geçti')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    boz()
