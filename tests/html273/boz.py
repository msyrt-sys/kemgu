"""Kural bozulduğunda gerçek masaüstü son olaya ulaşıp beklenen retleri vermeli."""
from kapi import KAYNAK, degis, kos, oku


def boz():
    s = oku(KAYNAK)
    for eski, yeni in [
        ('boy>(BELGE_SINIRI olarak tam64) veya boy>a.kalan', 'boy>1048576 veya boy>a.kalan'),
        ('a.baslik*HTML_BASLIK', '0*HTML_BASLIK'),
        ('eğer a.adres>0 { bag=no;', 'eğer a.adres<0 { bag=no;'),
        ('dizi_yaz(liste,kat-1,no+1)', 'dizi_yaz(liste,kat-1,no)'),
        ('dizi_ekle(v,124 olarak dtam8)', 'dizi_ekle(v,33 olarak dtam8)'),
    ]:
        s = degis(s, eski, yeni)
    try:
        kos(s, None)
    except AssertionError as hata:
        assert hata.args == (['icerik', 'html', 'bag', 'liste', 'tablo', 'son'],), hata
        print('KIRMIZI', hata)
    else:
        raise AssertionError('Bozuk ürün geçti')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    boz()
