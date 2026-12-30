"""Değişiklikleri yalnız geçici kopyaya uygula. Derleme ve süre hatası kanıt sayılmaz."""
from olc251 import Path, TemporaryDirectory, derle, kos, ext2, fat32

BOZ = [
    ('ext2_dizin', 'no=g.inode; mevcut=tamam(i);', 'no=g.inode;', 'bulunamadi'),
    ('ext2_dizin', 'eğer j<dizi_boyut(kalan) { mevcut=', 'eğer yanlış { mevcut=', 'bulunamadi'),
    ('ext2_dizin', 'eğer dizi_boyut(kalan)>0 { mevcut=', 'eğer yanlış { mevcut=', 'bulunamadi'),
    ('fat32_yaz', 'i = k.bas;', 'i = k.son + 1;', 'bozuk zincir'),
]


def dene(secim):
    with TemporaryDirectory(dir='build', prefix='red251-') as td:
        w = Path(td)
        ex, fa = ext2(w), fat32(w)
        for i in secim:
            *boz, beklenen = BOZ[i]
            with TemporaryDirectory(dir=w) as dizin:
                t = Path(dizin)
                tablo = derle(t, boz=boz)
                try:
                    kos(t, ex, fa, tablo)
                except AssertionError:
                    b = (t/'seri').read_text(encoding='utf-8')
                    print(i, boz[0], repr(b), flush=True)
                    if 'HATA251\n'+beklenen+'\n' not in b:
                        raise
                else:
                    raise AssertionError(('sessiz', boz))
    print('RED251 OK',len(secim))


if __name__ == '__main__':
    import sys
    dene(list(map(int,sys.argv[1:])) or range(len(BOZ)))
