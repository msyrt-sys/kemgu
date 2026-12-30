"""Sürücünün geçici kopyasında derlenen bozmalar. Hata nedeni bire bir aranır."""
from dene import Path, TemporaryDirectory, hazirla, buyume

BOZ = [
    (buyume, 'n=n-12;', 'n=n-11;', 'ext2 eksik dizin tablosu'),
    (buyume, 'ofs=(n/k)*4;', 'ofs=0;', 'ext2 dolu tablo yuvasi'),
    (buyume, 'eğer adet>12+k+k*k', 'eğer adet>12', 'ext2 uclu dolayli blok desteklenmiyor'),
]


def dene():
    if not __debug__:
        raise RuntimeError('Denetimler kapalı')
    for denetle, once, sonra, neden in BOZ:
        with TemporaryDirectory(dir='build', prefix='red258-') as td:
            w = Path(td)
            hazirla(w, ('ext2_yaz', once, sonra))
            try:
                denetle(w)
            except AssertionError as e:
                if neden not in str(e):
                    raise
                print('RED258', once, neden, flush=True)
            else:
                raise AssertionError(('sessiz bozma', once))
    print('RED258 OK', len(BOZ))


if __name__ == '__main__':
    dene()
