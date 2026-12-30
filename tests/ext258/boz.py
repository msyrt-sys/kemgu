"""Sürücünün geçici kopyasında derlenen bozmalar. Hata nedeni bire bir aranır."""
from dene import Path, TemporaryDirectory, hazirla, buyume, degisim

BOZ = [
    (buyume, '0x2f2f2f2f', '0x21212121', 'ret bekleniyordu'),
    (buyume, 'x|(x-0x01010101)', 'x|x', 'ret bekleniyordu'),
    (buyume, '0x80808080', '0x00808080', 'ret bekleniyordu'),
    (buyume, 'ext2_yama_asama(t,blok,EXT2_YAMA_VERI);\n            i.sektor_sayisi',
     'ext2_yama_asama(t,blok,EXT2_YAMA_DIZIN);\n            i.sektor_sayisi', 'tablo sırası'),
    (degisim, 'yer.blok,EXT2_YAMA_VERI', 'yer.blok,EXT2_YAMA_DIZIN', 'erken bırakma'),
    (degisim, 'eski.blok,EXT2_YAMA_KAYNAK', 'eski.blok,EXT2_YAMA_VERI', 'kaynak sırası'),
    (degisim, 'g.sonraki-i-ayir>=gereken', 'oku_le32(b,i)!=0 ve g.sonraki-i-ayir>=gereken', 'yuva yeniden kullanılmadı'),
    (degisim, 'eğer yer.inode!=0 { ver hata("var"); }\n                        değişken tur',
     'eğer yanlış { ver hata("var"); }\n                        değişken tur', 'ret bekleniyordu'),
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
            dosya = 'ext2_bicim' if '0x' in once else 'ext2_yaz'
            hazirla(w, (dosya, once, sonra))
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
