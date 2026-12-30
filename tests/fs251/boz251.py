"""Değişiklikleri yalnız geçici kopyaya uygula. Derleme ve süre hatası kanıt sayılmaz."""
from olc251 import Path, TemporaryDirectory, derle, kos, ext2, fat32

BOZ = [
    ('ext2_dizin', 'no=g.inode; mevcut=tamam(i);', 'no=g.inode;', 'bulunamadi'),
    ('ext2_dizin', 'eğer j<dizi_boyut(kalan) { mevcut=', 'eğer yanlış { mevcut=', 'bulunamadi'),
    ('ext2_dizin', 'eğer dizi_boyut(kalan)>0 { mevcut=', 'eğer yanlış { mevcut=', 'bulunamadi'),
    ('fat32_yaz', 'i = k.bas;', 'i = k.son + 1;', 'bozuk zincir'),
    ('ext2_degisim', 'i=(i/8+1)*8;', 'i=(i/8+5)*8;', 'ilk bos'),
    ('fat32_yaz', 'bos=bos+512;', 'bos=bos+511;', 'FSInfo'),
    ('fat32_yaz', 'eğer son-k==512 ve fat_grup_bos(imaj,yer,2048)', 'eğer son-k==512', 'FSInfo'),
    ('ext2_bicim', 'eğer c>127 { ascii=yanlış; }', 'eğer c>255 { ascii=yanlış; }', 'bozuk UTF8'),
    ('fat32_kisa_ad', 'c<=122 { c=c-32; }', 'c<=122 { c=c; }', 'cakisma'),
    ('yol_harf', '73 => { ver 305; }', '73 => { ver 105; }', 'katlama'),
    ('ext2_degisim', 'bayt_ekle(c,b,ilk,n);', 'bayt_ekle(c,b,0,n);', 'kopya'),
    ('fat32_imaj', 'bayt_ekle(baytlar,imaj,ofs,mevcut);',
     'eğer mevcut>0 ve mevcut<kb { mevcut=mevcut-1; } bayt_ekle(baytlar,imaj,ofs,mevcut);', 'seyrek onek'),
    ('fat32_yaz', '(oku_le32(imaj,yer)&268435455)==0', 'oku_le32(imaj,yer)==0', 'karma FAT'),
    ('ext2_bicim', '(ascii veya indeksli)', '(ascii veya doğru)', 'atlanmis UTF8'),
    ('ext2_degisim', '(eski|gecis[i])', '(gecis[i])', 'erken birak'),
    ('fat32_dizin', 'dizi_ekle(ad,kod olarak tam8)', 'dizi_ekle(ad,65 olarak tam8)', 'bulunamadi'),
    ('fat32_ara', 'ara_oku(a+24))!=0', 'ara_oku(a+16))!=0', 'karma FAT'),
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
