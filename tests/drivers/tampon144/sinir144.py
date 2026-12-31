"""İş aralığı ve çekirdek belleği için bağımsız kabul hesabı."""
from fractions import Fraction


def noktalar(adet):
    return [0, 25, 50, 75, *range(100, adet+1, 100)]


def denetle(ad, satirlar, adet, taban=False):
    x, canli, cerceve, bolge = zip(*satirlar)
    if list(x) != noktalar(adet):
        raise ValueError((ad, 'iş sayacı', x))
    if len(set(cerceve)) != 1:
        raise ValueError((ad, 'boş çerçeve', cerceve))
    # Sayılar tam. Bir baytlık artış yuvarlama içinde kaybolamaz.
    for alan, y in [('çekirdek', canli), ('bölge', bolge)]:
        m = len(x)
        egim = Fraction(m*sum(i*j for i, j in zip(x, y))-sum(x)*sum(y),
                        m*sum(i*i for i in x)-sum(x)**2)
        sabit = (sum(y)-egim*sum(x))/m
        sapma = max(abs(j-sabit-i*egim) for i, j in zip(x, y))
        print('EGIM144', ad, alan, float(egim), 'sapma', float(sapma))
        if not taban and (egim or max(y)-min(y)>65584 or y[-1]!=y[0]):
            raise ValueError((ad, alan, 'eğim veya sapma', y))
