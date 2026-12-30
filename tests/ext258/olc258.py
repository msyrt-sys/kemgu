"""ARM64 TCG pencerelerinde dört işlem. Süre puana girmez."""
from dene import Path, TemporaryDirectory, hazirla, imaj, islem, kos
from olc251 import sayac238

BOY = (1, 100, 500, 1500, 5000)
IS = ('oluştur', 'taşı', 'oku', 'sil')


def olc(w, tablo):
    dizinler = {n: [f'Belge-{i:05}.txt' for i in range(1, n+1)] for n in BOY}
    p = imaj(w/'hiz', dizinler, 4096)
    isler = []
    for d in BOY:
        x, y = 'Yeni-Belge.txt', 'Eski-Belge.txt'
        isler.extend([islem(0, x, veri=(42, 1), d=d), islem(2, x, y, d=d, ust=d),
                      islem(3, y, veri=(42, 1), d=d), islem(1, y, d=d)])
    sayac238.sifirla(w, tablo, len(isler))
    _, iz = kos(w, p, isler, say=True)
    say = sayac238.oku_sayac(w, tablo, len(isler))
    satir = {}
    for i, (profil, adim) in enumerate(zip(say, iz, strict=True)):
        n, is_ad = BOY[i//4], IS[i%4]
        komut = sum(profil.values())
        yazma = sum(bool(b) for o, b in adim)
        satir[n, is_ad] = komut
        print(n, is_ad, komut, yazma, len(adim)-yazma, sep='\t')
    return satir


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler kapalı')
    with TemporaryDirectory(dir='build', prefix='olc258-') as td:
        w = Path(td)
        olc(w, hazirla(w))
