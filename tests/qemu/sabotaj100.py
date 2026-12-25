"""Dalga 100 olumsuz kontrolleri. İzlenen dosyaları değiştirme."""
from kapi.ekran100 import KIPLER, denetle
from masa_piksel import ILK, model
from masa_ozet import ozetler


def ekran():
    for g, y in KIPLER:
        normal = model(g, y)

        def gunluk(v):
            return b'\n'.join([f'MASAUSTU HAZIR {g}x{y}'.encode(), *ozetler(v, g, y, ILK)])+b'\n'

        temiz = gunluk(normal)
        assert denetle(temiz) == (g, y)
        renk = bytearray(normal)
        renk[3*(64*g+64)] ^= 1
        # Bütün çizimi bir piksel sağa kaydır. Bölge adreslerini değiştirme.
        kayik = b''.join(normal[i:i+3]+normal[i:i+3*g-3] for i in range(0, len(normal), 3*g))
        for ad, bozuk in [('renk', gunluk(renk)), ('kayma', gunluk(kayik)),
                          ('çift', temiz*2), ('yarım', temiz[:-1])]:
            try:
                denetle(bozuk)
            except ValueError:
                print('KIRMIZI', g, ad)
            else:
                raise AssertionError((g, ad))


if __name__ == '__main__':
    ekran()
